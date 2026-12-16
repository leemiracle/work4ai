<!-- source: DeepWiki mcp.deepwiki.com · repo tigard-tools/tigard · page 4 Using Tigard with Software Tools · fetched 2026-11-16 -->

# Using Tigard with Software Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an overview of host-side workflows across the various protocols supported by Tigard. Tigard acts as a bridge between host-side software tools and target hardware by leveraging the FT2232H multi-protocol capabilities [README.md:6], directional level shifters [README.md:53], and configurable mode/voltage switches [README.md:54-55]. 

For detailed step-by-step instructions, hookup guides, and specific tool configurations, refer to the child pages linked below.

Sources: `README.md:6`, `README.md:53-55`

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Terminal Emulator"] --> B["UART Serial Port"]
        C["Flash Dump Tool"] --> D["SPI Flash Memory"]
        E["JTAG Debugger"] --> F["Target SoC / FPGA"]
    end

    subgraph "Code Entity Space"
        B --> G["/dev/ttyUSB0 (README.md:109)"]
        D --> H["flashrom ft2232_spi (README.md:133)"]
        D --> I["pyftdi SerialFlashManager (README.md:145)"]
        F --> J["OpenOCD / UrJTAG (README.md:40)"]
        F --> K["iceprog iCE40 (README.md:43)"]
        F --> L["avrdude AVR (README.md:44)"]
    end
```
*Figure 1: Mapping natural language hardware hacking workflows to host-side software tools and code/device entities.*

Sources: `README.md:40-44`, `README.md:109`, `README.md:133`, `README.md:145`

## UART, SPI and I2C Workflows

Tigard's dual-port architecture dedicates its first FT2232H channel to asynchronous serial communication via the UART header, while the second channel handles synchronous protocols [README.md:52]. Host-side interaction with UART is achieved using standard serial utilities like `screen` or `minicom` connecting to the primary USB-serial device node [README.md:39, 109]. For SPI and I2C, the mode selection switch must be set accordingly (`SPI/JTAG` or `SWD/I2C`) to route the MPSSE signals through the level shifters [README.md:55, 88]. SPI flash memory chips can be accessed using `flashrom` or Python-based `pyftdi` scripts, while I2C peripherals utilize corresponding FTDI abstraction libraries [README.md:41-42, 132-151].

For detailed pinouts, header configurations, and command-line examples, see [UART, SPI and I2C Workflows](#4.1).

Sources: `README.md:39-42`, `README.md:52-55`, `README.md:88-97`, `README.md:132-151`

```mermaid
graph TD
    subgraph "Protocol Selection"
        M[ModeSwitch] -->|SPI_JTAG| N[SPIHeader]
        M -->|SWD_I2C| O[I2CHeader]
    end

    subgraph "Host Software Tools"
        N --> P[flashrom_ft2232_spi]
        N --> Q[pyftdi_SerialFlashManager]
        O --> R[pyftdi_I2cController]
    end
```
*Figure 2: Protocol routing governed by the mode switch and associated host software tools.*

Sources: `README.md:88-97`, `README.md:132-151`

## JTAG, SWD and FPGA/AVR Workflows

For advanced debugging, boundary scan, and device programming, Tigard interfaces directly with standard debugging frameworks [README.md:40]. JTAG and SWD connections are established using either the dedicated JTAG header or the Cortex 10-pin header [README.md:23-25], with level-shifted voltage references configured via the on-board voltage switch [README.md:54, 77]. Host-side debugging and boundary scan operations are driven by OpenOCD and UrJTAG [README.md:40]. Additionally, specialized target programming workflows are supported, such as configuring iCE40 FPGAs via `iceprog` and programming AVR microcontrollers using `avrdude` [README.md:43-44].

For OpenOCD configuration snippets, Black Magic Probe integration, and FPGA/AVR programming commands, see [JTAG, SWD and FPGA/AVR Workflows](#4.2).

Sources: `README.md:23-27`, `README.md:40-44`, `README.md:54`, `README.md:77`

---

