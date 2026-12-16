<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/titanm · page 4 bin2rec: Firmware Recovery Utility · fetched 2026-11-16 -->

# bin2rec: Firmware Recovery Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BHUSA_2022/Titan_BHUSA.pdf](BHUSA_2022/Titan_BHUSA.pdf)
- [README.md](README.md)
- [nugget_toolkit/README.md](nugget_toolkit/README.md)

</details>



The `bin2rec` utility is a collection of Python scripts designed to facilitate firmware recovery and downgrade for the Google Titan M (Citadel) chip. Its primary function is to convert standard Citadel firmware binaries into `.rec` files compatible with the chip's SPI rescue mode, and vice versa. This utility was instrumental in the research presented at Black Hat Europe 2021 and ROOTS 2021, specifically for enabling the BROM extraction process by downgrading firmware to vulnerable versions [README.md:1-9]().

### Utility Overview

The toolkit consists of two main scripts located in the `bin2rec/` directory:
*   `bin2rec.py`: The core script used to pack raw firmware partitions into the rescue format or unpack `.rec` files back into binary format.
*   `extract-rw_a.py`: A helper script used to isolate the `RW_A` partition from a full Citadel firmware image, which is the required input for the rescue conversion.

### Component Interaction

The following diagram illustrates how the `bin2rec` tools interact with firmware images and the Titan M hardware.

**Firmware Conversion and Recovery Flow**

```mermaid
graph TD
    subgraph "Input Space"
        A["Full Firmware Image (.bin)"]
    end

    subgraph "bin2rec Tooling"
        B["extract-rw_a.py"]
        C["RW_A Partition Binary"]
        D["bin2rec.py (Pack Mode)"]
        E[".rec File"]
    end

    subgraph "Target Space (Titan M)"
        F["SPI Rescue Interface"]
        G["Titan M RW_A Flash"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [README.md:8-10](), [nugget_toolkit/README.md:43-46]()

### SPI Rescue Workflow

The SPI rescue feature is a built-in recovery mechanism of the Titan M chip that allows the Application Processor (AP) to push a firmware update over the SPI bus even when the main OS is not fully functional. This utility leverages this feature to perform "controlled downgrades." 

For example, to exploit vulnerabilities like the BROM leak, researchers must first downgrade the chip to a specific vulnerable version, such as `ec_2020-09-25.bin` [nugget_toolkit/README.md:45-46](). The workflow involves:
1.  Extracting the `RW_A` section from the target firmware.
2.  Converting that section into a `.rec` file using `bin2rec.py`.
3.  Initiating the SPI rescue protocol from the Android host.

For a detailed step-by-step guide on this process, see [SPI Rescue Workflow](#4.1).

### .rec File Format

The `.rec` file is a specific encapsulation format required by the Titan M's bootloader during the SPI rescue process. It is not a simple raw binary; it includes specific headers and structure that the chip validates before writing to the internal flash partitions. 

The `bin2rec.py` script handles the complexity of this format, including the correct alignment of the `RW_A` partition data. The `extract-rw_a.py` script ensures that only the relevant portion of the multi-partition firmware image (which typically contains RO, RW_A, and RW_B sections) is processed.

For technical details on the structure of these files and partition offsets, see [rec File Format](#4.2).

### Code Entity Mapping

The following diagram maps the logical recovery steps to the specific scripts and entities within the `bin2rec` project.

**bin2rec Entity Mapping**

```mermaid
graph LR
    subgraph "Script Entities"
        S1["extract-rw_a.py"]
        S2["bin2rec.py"]
    end

    subgraph "Data Entities"
        D1["Full Image"]
        D2["RW_A Binary"]
        D3["Rescue Record (.rec)"]
    end

    subgraph "Hardware Targets"
        H1["SPI Bus"]
        H2["Citadel Flash"]
    end

    D1 -- "Input to" --> S1
    S1 -- "Produces" --> D2
    D2 -- "Input to" --> S2
    S2 -- "Generates" --> D3
    D3 -- "Transmitted via" --> H1
    H1 -- "Writes to" --> H2
```

Sources: [README.md:8-10](), [nugget_toolkit/README.md:43-53]()

---

