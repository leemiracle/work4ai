<!-- source: DeepWiki mcp.deepwiki.com · repo tigard-tools/tigard · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [tigard-render.png](tigard-render.png)
- [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl](tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl)
- [tigard.pretty/Tigard_Logo.kicad_mod](tigard.pretty/Tigard_Logo.kicad_mod)

</details>



## Purpose and Scope
Tigard is an open-source, FTDI FT2232H-based multi-protocol hardware hacking interface designed for seamless interaction with diverse target systems [README.md:4-6](). Unlike standard breakout boards, Tigard integrates dual-port operation [README.md:52](), high-performance directional level shifters (1.8V to 5.5V) [README.md:53](), flexible power selection switches [README.md:54](), and mode-selection circuitry [README.md:55]() into a single robust hardware tool. 

The repository houses the complete open hardware design, including the KiCad schematic and PCB layout [tigard-render.png:1-2](), custom symbol and footprint libraries, 3D shape models [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:1-19](), and documentation. The project is licensed under the Creative Commons Attribution-ShareAlike 4.0 International License [LICENSE.txt:1-4]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MultiProtocolHardwareInterface"] --> B["VoltageAndPowerControl"]
        A --> C["SignalLevelShifting"]
    end
    subgraph "CodeEntitySpace"
        D["README.md"] --> E["FT2232HQ"]
        F["tigard.sch"] --> G["AP7365"]
        F --> H["SN74LVC8T245"]
        I["tigard.kicad_pcb"] --> J["Edge.Cuts"]
    end
    
    style A stroke:#333,stroke-width:2px
    style D stroke:#333,stroke-width:2px
```
*Sources: [README.md:4-6](), [README.md:48-58](), [LICENSE.txt:1-4]()*

---

## Repository Structure and Project Layout
The repository is structured around a central KiCad project containing schematic capture files, board layout files, custom libraries, and production output artifacts. 

For detailed information on project configuration files, library table mappings (`fp-lib-table`/`sym-lib-table`), `.gitignore` artifact policies, and production output directories, see [Repository Layout and KiCad Project Setup](#1.1).

```mermaid
graph TD
    Root["tigard-tools/tigard"] --> Pro["tigard.pro"]
    Root --> Sch["tigard.sch"]
    Root --> Pcb["tigard.kicad_pcb"]
    Root --> Pretty["tigard.pretty"]
    Root --> Shapes["tigard.3dshapes"]
    Root --> License["LICENSE.txt"]
    Root --> Readme["README.md"]

    style Root stroke:#333,stroke-width:2px
```
*Sources: [README.md:4-6](), [LICENSE.txt:1-4]()*, [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:1-19](), [tigard.pretty/Tigard_Logo.kicad_mod:1-5]()

---

## Board Features and Operating Modes
Tigard incorporates switch-selectable voltage references and mode multiplexing to adapt its I/O pins for protocols such as UART, SPI, I2C, JTAG, and SWD. It supports target-powered, Tigard-powered, and self-powered topologies alongside diagnostic LEDs [README.md:48-58]().

For detailed configuration procedures, switch matrix layouts, and operating state definitions, see [Board Features and Operating Modes](#1.2).

*Sources: [README.md:48-58](), [README.md:59-98]()*

---

