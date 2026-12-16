<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/ibex · page 5 Example Systems · fetched 2026-11-19 -->

# Example Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/simple_system/README.md](examples/simple_system/README.md)
- [examples/sw/benchmarks/README.md](examples/sw/benchmarks/README.md)
- [examples/sw/benchmarks/coremark/Makefile](examples/sw/benchmarks/coremark/Makefile)
- [examples/sw/benchmarks/coremark/ibex/core_portme.c](examples/sw/benchmarks/coremark/ibex/core_portme.c)
- [examples/sw/benchmarks/coremark/ibex/core_portme.h](examples/sw/benchmarks/coremark/ibex/core_portme.h)
- [examples/sw/benchmarks/coremark/ibex/core_portme.mak](examples/sw/benchmarks/coremark/ibex/core_portme.mak)
- [examples/sw/benchmarks/coremark/ibex/ee_printf.c](examples/sw/benchmarks/coremark/ibex/ee_printf.c)
- [examples/sw/simple_system/common/common.mk](examples/sw/simple_system/common/common.mk)
- [examples/sw/simple_system/common/crt0.S](examples/sw/simple_system/common/crt0.S)
- [examples/sw/simple_system/common/link.ld](examples/sw/simple_system/common/link.ld)
- [examples/sw/simple_system/common/simple_system_common.c](examples/sw/simple_system/common/simple_system_common.c)
- [examples/sw/simple_system/common/simple_system_common.h](examples/sw/simple_system/common/simple_system_common.h)
- [examples/sw/simple_system/common/simple_system_regs.h](examples/sw/simple_system/common/simple_system_regs.h)
- [examples/sw/simple_system/hello_test/hello_test.c](examples/sw/simple_system/hello_test/hello_test.c)
- [shared/rtl/sim/simulator_ctrl.sv](shared/rtl/sim/simulator_ctrl.sv)
- [vendor/patches/eembc_coremark/0001-no-minimum-run-time.patch](vendor/patches/eembc_coremark/0001-no-minimum-run-time.patch)

</details>



This page provides an overview of the example systems included in the Ibex repository. These systems demonstrate how to integrate the Ibex RISC-V core with memories and peripherals, serving as reference designs for simulation and FPGA deployment.

## Simple System

The Simple System is a minimalist Ibex-based environment intended for standalone simulation. It allows users to run binaries (ELF or VMEM) and observe core behavior through logs and performance counters.

### System Architecture

The `ibex_simple_system` encapsulates the core and basic infrastructure required for execution:

```mermaid
flowchart TB
    subgraph "ibex_simple_system.sv"
        Core["ibex_top_tracing<br>(u_top_tracing)"]
        RAM["ram_2p<br>(u_ram)"]
        SimCtrl["simulator_ctrl<br>(u_simulator_ctrl)"]
        Timer["timer<br>(u_timer)"]
        Bus["bus_interconnect<br>(u_bus)"]
    end
    
    Core -- "instr_req" --> RAM
    Core -- "data_req" --> Bus
    Bus --> RAM
    Bus --> SimCtrl
    Bus --> Timer
    Timer -- "timer_irq" --> Core
    
    classDef codeEntity font-family:monospace, font-size:12px;
    class Core,RAM,SimCtrl,Timer,Bus codeEntity;
```

The system components include:
1.  **Ibex Core**: The processor instance, typically `ibex_top_tracing` to enable instruction logging [examples/simple_system/README.md:116-117]().
2.  **Memory**: A 1MB dual-port RAM [examples/simple_system/README.md:160]().
3.  **Simulator Control**: A peripheral used to output ASCII characters to `ibex_simple_system.log` and signal simulation termination [shared/rtl/sim/simulator_ctrl.sv:9-14]().
4.  **Timer**: A RISC-V compliant machine timer for generating interrupts [examples/simple_system/README.md:9]().

Sources: [examples/simple_system/README.md:1-10](), [shared/rtl/sim/simulator_ctrl.sv:5-20]()

### Memory Map and Software

The system uses a fixed memory map defined in both the RTL and the software header `simple_system_regs.h`.

| Entity | Address | Description |
| :--- | :--- | :--- |
| `SIM_CTRL_OUT` | `0x20000` | Write ASCII characters to simulation log [examples/sw/simple_system/common/simple_system_regs.h:9]() |
| `SIM_CTRL_CTRL` | `0x20008` | Write `1` to halt the simulation [examples/sw/simple_system/common/simple_system_regs.h:10]() |
| `TIMER_MTIME` | `0x30000` | RISC-V `mtime` register [examples/sw/simple_system/common/simple_system_regs.h:13]() |
| `RAM` | `0x100000` | 1MB Instruction/Data memory [examples/sw/simple_system/common/link.ld:13]() |

For details on simulation setup, memory mapping, and the CoreMark benchmark, see [Simple System](#5.1).

Sources: [examples/sw/simple_system/common/simple_system_regs.h:8-17](), [examples/sw/simple_system/common/link.ld:13-32]()

## FPGA Examples

Ibex provides ready-to-use examples for FPGA development boards, specifically targeting the Digilent Arty A7 series (A7-35 and A7-100). These examples bridge the gap between RTL simulation and physical hardware.

### Hardware-Software Mapping

The FPGA targets use a specific top-level RTL and constraint files to map Ibex signals to physical board pins (e.g., LEDs, Switches, and UART).

```mermaid
flowchart LR
    subgraph "Code Space"
        Top["top_artya7.sv"]
        CLK["clkgen_xilinx.sv"]
        SW["led_demo.c"]
    end

    subgraph "Physical Space"
        FPGA["Xilinx Artix-7"]
        LED["Board LEDs"]
        OSC["100MHz Oscillator"]
    end

    Top -- "instantiates" --> CLK
    CLK -- "drives" --> FPGA
    OSC -- "input to" --> CLK
    SW -- "writes to GPIO" --> Top
    Top -- "PMOD/Header" --> LED

    classDef codeEntity font-family:monospace, font-size:12px;
    class Top,CLK,SW codeEntity;
```

The FPGA designs include:
*   **Clock Generation**: Utilizing Xilinx-specific primitives to derive internal clocks from the onboard oscillator.
*   **Pin Constraints**: XDC files defining the mapping of the Ibex SoC signals to the Arty A7 hardware.
*   **Demo Software**: A simple LED flasher application that demonstrates basic GPIO control and timing.

For details on board support, pinouts, and synthesis instructions, see [FPGA Examples](#5.2).

Sources: [examples/sw/simple_system/common/link.ld:9-12](), [examples/simple_system/README.md:1-11]()

## Benchmarking

Ibex includes a port of the **CoreMark** benchmark to evaluate performance. The benchmark is integrated into the Simple System environment using a specialized porting layer.

*   **Timing**: Uses the `mcycle` CSR via `barebones_clock()` [examples/sw/benchmarks/coremark/ibex/core_portme.c:36-42]().
*   **Output**: Results and performance counters are dumped via `ee_printf` which redirects to the `simulator_ctrl` peripheral [examples/sw/benchmarks/coremark/ibex/core_portme.c:87-98]().
*   **Configurations**: Performance can be measured across different core configurations (e.g., `small` vs `maxperf-pmp-bmfull`) to see the impact of features like the instruction cache [examples/sw/benchmarks/README.md:13-26]().

Sources: [examples/sw/benchmarks/README.md:30-40](), [examples/sw/benchmarks/coremark/ibex/core_portme.c:59-83]()

---

