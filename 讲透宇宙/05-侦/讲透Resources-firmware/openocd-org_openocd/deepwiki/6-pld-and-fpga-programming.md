<!-- source: DeepWiki mcp.deepwiki.com · repo openocd-org/openocd · page 6 PLD and FPGA Programming · fetched 2026-11-16 -->

# PLD and FPGA Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pld/certus.c](src/pld/certus.c)
- [src/pld/certus.h](src/pld/certus.h)
- [src/pld/ecp2_3.c](src/pld/ecp2_3.c)
- [src/pld/ecp2_3.h](src/pld/ecp2_3.h)
- [src/pld/ecp5.c](src/pld/ecp5.c)
- [src/pld/ecp5.h](src/pld/ecp5.h)
- [src/pld/efinix.c](src/pld/efinix.c)
- [src/pld/gatemate.c](src/pld/gatemate.c)
- [src/pld/gowin.c](src/pld/gowin.c)
- [src/pld/lattice.c](src/pld/lattice.c)
- [src/pld/lattice.h](src/pld/lattice.h)
- [src/pld/lattice_cmd.h](src/pld/lattice_cmd.h)
- [src/pld/pld.c](src/pld/pld.c)
- [src/pld/pld.h](src/pld/pld.h)
- [src/pld/virtex2.c](src/pld/virtex2.c)
- [src/pld/virtex2.h](src/pld/virtex2.h)
- [src/pld/xilinx_bit.c](src/pld/xilinx_bit.c)
- [src/pld/xilinx_bit.h](src/pld/xilinx_bit.h)
- [src/server/ipdbg.c](src/server/ipdbg.c)
- [src/server/ipdbg.h](src/server/ipdbg.h)
- [src/svf/svf.c](src/svf/svf.c)
- [src/xsvf/xsvf.c](src/xsvf/xsvf.c)
- [src/xsvf/xsvf.h](src/xsvf/xsvf.h)
- [tcl/board/bemicro_cycloneiii.cfg](tcl/board/bemicro_cycloneiii.cfg)
- [tcl/board/certuspro_evaluation.cfg](tcl/board/certuspro_evaluation.cfg)
- [tcl/board/ecp5_evaluation.cfg](tcl/board/ecp5_evaluation.cfg)
- [tcl/board/gatemate_eval.cfg](tcl/board/gatemate_eval.cfg)
- [tcl/board/gowin_runber.cfg](tcl/board/gowin_runber.cfg)
- [tcl/board/trion_t20_bga256.cfg](tcl/board/trion_t20_bga256.cfg)
- [tcl/fpga/efinix_titanium.cfg](tcl/fpga/efinix_titanium.cfg)
- [tcl/fpga/efinix_trion.cfg](tcl/fpga/efinix_trion.cfg)
- [tcl/fpga/gatemate.cfg](tcl/fpga/gatemate.cfg)
- [tcl/fpga/lattice_certus.cfg](tcl/fpga/lattice_certus.cfg)
- [tcl/fpga/lattice_certuspro.cfg](tcl/fpga/lattice_certuspro.cfg)

</details>



This page provides a high-level overview of OpenOCD's Programmable Logic Device (PLD) subsystem. It covers the `pld` abstraction layer, the various FPGA and CPLD families supported, the process of loading bitstreams via JTAG, and the IPDBG hardware debugging interface for FPGAs. Detailed information for specific device families and advanced topics are covered in child pages.

## The PLD Abstraction Layer

OpenOCD provides a generic `pld` abstraction layer to interact with Programmable Logic Devices. This layer defines a common interface for creating, configuring, and programming PLD devices, regardless of their underlying architecture or vendor. Each supported PLD family implements a `pld_driver` structure, which contains function pointers for operations like loading bitstreams, managing JTAG-SPI passthrough, and handling IPDBG hubs [src/pld/pld.h:31-43]().

PLD devices are created using the `pld create` command, which takes a device name and a driver name as arguments [src/pld/pld.c:161-164](). For example, `pld create myfpga.pld virtex2` would create a PLD device named `myfpga.pld` using the `virtex2` driver. The `pld_device` structure holds a pointer to its associated `pld_driver` and a `driver_priv` field for driver-specific data [src/pld/pld.h:49-53]().

The `pld_drivers` array [src/pld/pld.c:19-26]() lists all registered PLD drivers, including:
- `efinix_pld`
- `gatemate_pld`
- `gowin_pld`
- `intel_pld`
- `lattice_pld`
- `virtex2_pld`

This modular design allows for easy extension to new PLD architectures.

Sources:
- [src/pld/pld.c:19-26]()
- [src/pld/pld.c:161-164]()
- [src/pld/pld.h:31-43]()
- [src/pld/pld.h:49-53]()

### PLD Device Management

OpenOCD manages a linked list of `pld_device` structures [src/pld/pld.c:29](). Devices can be retrieved by their name or by a numerical index (though using names is preferred and numerical indexing is deprecated) [src/pld/pld.c:31-70](). The `pld devices` command can be used to list all configured PLD devices [src/pld/pld.c:233-246]().

The core functionality for loading bitstreams is handled by the `pld_driver->load` function [src/pld/pld.h:35](). This function takes the `pld_device` and the filename of the bitstream as input [src/pld/pld.c:282](). Before loading, OpenOCD performs checks on the bitstream file, such as ensuring it exists and is not empty [src/pld/pld.c:263-277]().

Sources:
- [src/pld/pld.c:29]()
- [src/pld/pld.c:31-70]()
- [src/pld/pld.c:233-246]()
- [src/pld/pld.c:282]()
- [src/pld/pld.c:263-277]()
- [src/pld/pld.h:35]()

## Supported FPGA and CPLD Families

OpenOCD supports a variety of FPGA and CPLD families from different vendors. Each family typically has a dedicated driver and configuration files.

### Xilinx FPGAs

OpenOCD provides extensive support for Xilinx FPGAs and CPLDs, including:
- **Virtex-II/4/5/6/7 series**: These devices are often configured using the `virtex2` PLD driver [src/pld/virtex2.c](). Configuration files like `tcl/cpld/xilinx-xc7.cfg` and `tcl/cpld/xilinx-xc6s.cfg` define the JTAG TAPs and associate them with the `virtex2` driver.
- **UltraScale**: Support for UltraScale devices (Kintex, Virtex, Zynq) is also available, with specific IR lengths and expected IDs defined in configuration files such as `tcl/cpld/xilinx-xcu.cfg`.
- **Zynq-7000 and ZynqMP SoCs**: These devices integrate ARM processors with Xilinx programmable logic. OpenOCD can configure both the ARM cores and the programmable logic. For example, `tcl/target/zynq_7000.cfg` configures both the ARM Cortex-A cores and the Zynq PL using the `virtex2` driver.

For details on Xilinx device support, bitstream parsing, and advanced features like XVC and BSCAN-SPI passthrough, see [Xilinx FPGA/CPLD Support](#6.1).

Sources:
- [src/pld/virtex2.c]()
- [tcl/cpld/xilinx-xc7.cfg]()
- [tcl/cpld/xilinx-xc6s.cfg]()
- [tcl/cpld/xilinx-xcu.cfg]()
- [tcl/target/zynq_7000.cfg]()

### Lattice and Other FPGAs

OpenOCD also supports FPGAs from other vendors:
- **Lattice Semiconductor**: This includes families like ECP2, ECP3, ECP5, CertusNX, and CertusPro. The `lattice` driver [src/pld/lattice.c]() handles these devices, often identifying them by their JTAG IDCODE [src/pld/lattice.c:87-97]().
- **Gowin Semiconductor**: Gowin FPGAs are supported through their dedicated driver [src/pld/gowin.c]().
- **Efinix**: Trion and Titanium FPGAs from Efinix are also supported [src/pld/efinix.c]().
- **GateMate**: GateMate FPGAs have their own driver [src/pld/gatemate.c]() and can load bitstreams from `.bit` or `.cfg` files [src/pld/gatemate.c:154-158]().
- **Intel/Altera**: Generic support for Intel/Altera devices is also available.

For detailed information on Lattice and other FPGA support, including the `raw_bit` bitstream format and how new PLD drivers are registered, see [Lattice and Other FPGA Support](#6.2).

Sources:
- [src/pld/lattice.c]()
- [src/pld/lattice.c:87-97]()
- [src/pld/gowin.c]()
- [src/pld/efinix.c]()
- [src/pld/gatemate.c]()
- [src/pld/gatemate.c:154-158]()

## Bitstream Loading via JTAG

The primary method for programming PLDs in OpenOCD is through JTAG. Bitstream files, which contain the configuration data for the FPGA, are loaded onto the device via the JTAG TAP.

Each PLD driver implements a `load` function that handles the specific programming sequence for its device family. For example, the `virtex2_load` function [src/pld/virtex2.c:228-261]() reads a Xilinx `.bit` file using `xilinx_read_bit_file` [src/pld/xilinx_bit.c:59-122]() and then sends the configuration data over JTAG. Similarly, the `gatemate_load` function [src/pld/gatemate.c:181-213]() reads either a `.bit` or `.cfg` file and sends it to the GateMate device.

The bitstream loading process typically involves:
1.  **Preparing the device**: This might include sending specific JTAG instructions like `JPROG_B` to put the device into programming mode [src/pld/virtex2.c:180-182]().
2.  **Sending the bitstream data**: The actual bitstream data is transferred via JTAG DR scans [src/pld/virtex2.c:254-255]().
3.  **Cleaning up/Starting the device**: After the bitstream is loaded, instructions like `JSTART` or `BYPASS` might be sent to initiate the FPGA's operation [src/pld/virtex2.c:203-210]().

Sources:
- [src/pld/virtex2.c:228-261]()
- [src/pld/virtex2.c:180-182]()
- [src/pld/virtex2.c:254-255]()
- [src/pld/virtex2.c:203-210]()
- [src/pld/xilinx_bit.c:59-122]()
- [src/pld/gatemate.c:181-213]()
- [src/pld/gatemate.c:154-158]()

## IPDBG Hardware Debugging Interface

OpenOCD includes an IPDBG (In-circuit Programmable Debugger) interface for hardware debugging within FPGAs. This allows for communication with custom debug logic implemented within the programmable fabric.

The IPDBG system operates through "hubs" and "services" [src/server/ipdbg.c:40-81](). An `ipdbg_hub` represents a debug access point within the FPGA, typically associated with a JTAG TAP and a specific user instruction [src/server/ipdbg.c:63-64](). `ipdbg_service` instances are created for each debug tool connected to a hub [src/server/ipdbg.c:187-196]().

### IPDBG Architecture
```mermaid
graph TD
    A[OpenOCD Application] --> B(JTAG Transport Layer)
    B --> C(JTAG TAP)
    C --> D[PLD Driver]
    D --> E[pld_device]
    E --> F[ipdbg_hub]
    F --> G[ipdbg_service]
    G --> H[Debug Tool/Client]

    subgraph "OpenOCD Core"
        A
        B
        C
        D
        E
        F
        G
    end

    subgraph "FPGA Fabric"
        C -- JTAG Chain --> "FPGA JTAG Boundary Scan"
        "FPGA JTAG Boundary Scan" -- User Instruction --> "Custom Debug Logic (IPDBG Hub)"
        "Custom Debug Logic (IPDBG Hub)" -- Data Exchange --> "Debug Modules (IPDBG Services)"
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
```
Title: IPDBG System Overview

Sources:
- [src/server/ipdbg.c:40-81]()

The `pld_ipdbg_hub` structure [src/pld/pld.h:18-21]() within the `pld` subsystem links a JTAG TAP to a user IR code, enabling the PLD driver to provide the necessary information for IPDBG. This allows OpenOCD to establish communication channels with debug IP instantiated within the FPGA.

Sources:
- [src/pld/pld.h:18-21]()

---

