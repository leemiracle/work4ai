<!-- source: DeepWiki mcp.deepwiki.com · repo bigbigmdm/IMSProg · extra page SPI NAND Flash Protocol · fetched 2026-11-16 -->

# SPI NAND Flash Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_programmer/database/IMSProg.Dat](IMSProg_programmer/database/IMSProg.Dat)
- [IMSProg_programmer/dialogbbm.cpp](IMSProg_programmer/dialogbbm.cpp)
- [IMSProg_programmer/dialognandsr.cpp](IMSProg_programmer/dialognandsr.cpp)
- [IMSProg_programmer/dialognandsr.h](IMSProg_programmer/dialognandsr.h)
- [IMSProg_programmer/dialognandsr.ui](IMSProg_programmer/dialognandsr.ui)
- [IMSProg_programmer/dialogsecurity.cpp](IMSProg_programmer/dialogsecurity.cpp)
- [IMSProg_programmer/snorcmd_api.h](IMSProg_programmer/snorcmd_api.h)
- [IMSProg_programmer/spi_nor_flash.c](IMSProg_programmer/spi_nor_flash.c)

</details>



The SPI NAND Flash protocol implementation in IMSProg manages the unique requirements of NAND memory, which differ significantly from standard SPI NOR Flash. This includes handling a two-stage data transfer process, managing Error Correction Code (ECC) engines, detecting factory-marked bad blocks, and addressing the Out-Of-Bounds (OOB) or "spare" areas used for metadata and ECC parity.

## Data Flow: Two-Stage Read/Write

Unlike NOR Flash, which allows direct random access to memory, SPI NAND requires data to be moved through an internal cache register.

### Page Read Process
Reading data from the NAND array involves two distinct SPI operations:
1.  **Page Data Read (Array to Cache):** The `0x13` opcode triggers the transfer of a physical page from the NAND array to the internal cache register [IMSProg_programmer/spi_nor_flash.c:380-384]().
2.  **Read from Cache (Cache to Host):** Once the data is in the cache, the `0x03` (Read) or `0x0B` (Fast Read) opcode is used to clock the data out to the programmer [IMSProg_programmer/spi_nor_flash.c:395-401]().

### Page Write Process
Writing data follows a similar two-stage sequence:
1.  **Load Program Data (Host to Cache):** The `0x02` opcode loads data from the host into the internal cache [IMSProg_programmer/spi_nor_flash.c:486-490]().
2.  **Program Execute (Cache to Array):** The `0x10` opcode initiates the physical programming of the cache contents into the NAND array [IMSProg_programmer/spi_nor_flash.c:498-502]().

### NAND Read/Write Pipeline
The following diagram illustrates the interaction between host functions and the NAND hardware cache.

**Title: SPI NAND Data Transfer Pipeline**
```mermaid
sequenceDiagram
    participant H as Host (nand_page_read)
    participant C as NAND Cache Register
    participant A as NAND Array
    
    Note over H, A: READ SEQUENCE
    H->>A: Opcode 0x13 (Page Data Read)
    A->>C: Transfer Page to Cache
    H->>H: nand_wait_ready()
    H->>C: Opcode 0x03 (Read from Cache)
    C->>H: Return Data Bytes
    
    Note over H, A: WRITE SEQUENCE
    H->>H: nand_write_enable()
    H->>C: Opcode 0x02 (Load Program Data)
    H->>A: Opcode 0x10 (Program Execute)
    H->>H: nand_wait_ready()
```
**Sources:** [IMSProg_programmer/spi_nor_flash.c:378-406](), [IMSProg_programmer/spi_nor_flash.c:476-508]()

## Core NAND Functions

The NAND implementation is encapsulated in `spi_nor_flash.c` and exposed via `snorcmd_api.h`.

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `nand_page_read` | Reads a single page. | Executes `0x13` followed by `0x03` [IMSProg_programmer/spi_nor_flash.c:378-406](). |
| `nand_page_write` | Writes a single page. | Executes `0x02` followed by `0x10` [IMSProg_programmer/spi_nor_flash.c:476-508](). |
| `nand_block_read` | Loops over pages in a block. | Iterates using `nand_page_read` [IMSProg_programmer/spi_nor_flash.c:408-428](). |
| `nand_block_write` | Loops over pages in a block. | Iterates using `nand_page_write` [IMSProg_programmer/spi_nor_flash.c:510-530](). |
| `nand_checkBadBlock` | Checks for Bad Block Markers. | Reads the first byte of the spare area (OOB) [IMSProg_programmer/spi_nor_flash.c:575-601](). |
| `nand_ECCEnable` | Enables internal ECC. | Sets Bit 4 of Configuration Register (`0xB0`) [IMSProg_programmer/spi_nor_flash.c:532-552](). |

**Sources:** [IMSProg_programmer/spi_nor_flash.c:378-601](), [IMSProg_programmer/snorcmd_api.h:41-52]()

## Bad Block Management (BBM)

NAND Flash chips often ship with factory-marked bad blocks. IMSProg handles this through the `nand_checkBadBlock` function, which reads the specific offset in the spare area where manufacturers place the Bad Block Marker (BBM) — typically the first byte of the OOB area [IMSProg_programmer/spi_nor_flash.c:575-601]().

In the GUI, the `DialogBBM` class provides a scanning utility that iterates through all blocks and populates a table of corrupted areas by calling `nand_checkBadBlock` for each block index [IMSProg_programmer/dialogbbm.cpp:45-94]().

**Sources:** [IMSProg_programmer/spi_nor_flash.c:575-601](), [IMSProg_programmer/dialogbbm.cpp:62-84]()

## Register Management and ECC

SPI NAND chips use specific registers (Configuration, Status, and Protection) located at internal addresses (e.g., `0xA0`, `0xB0`, `0xC0`).

### ECC Control
Internal ECC is critical for data integrity but may need to be disabled for raw data recovery.
*   **Enable:** `nand_ECCEnable` writes to register `0xB0` to set the ECC-E bit [IMSProg_programmer/spi_nor_flash.c:532-552]().
*   **Disable:** `nand_ECCDisable` clears the same bit [IMSProg_programmer/spi_nor_flash.c:554-573]().

### NAND Status Register Dialog
The `DialogNANDSr` class provides a visual interface for these registers. It reads registers `0x0F` (Get Features) and displays bitwise status for WIP (Write In Progress), WEL (Write Enable Latch), and ECC status [IMSProg_programmer/dialognandsr.cpp:90-120]().

**Title: NAND Register Logic Mapping**
```mermaid
graph TD
    subgraph "Code Entities"
        F1["nand_ECCEnable()"]
        F2["nand_ECCDisable()"]
        D1["DialogNANDSr::on_pushButton_read_clicked()"]
    end

    subgraph "Hardware Protocol"
        OP1["Opcode 0x1F (Set Features)"]
        OP2["Opcode 0x0F (Get Features)"]
        REG["Reg 0xB0 (Configuration)"]
        BIT["Bit 4 (ECC-E)"]
    end

    F1 --> OP1
    F2 --> OP1
    OP1 --> REG
    REG --> BIT
    D1 --> OP2
    OP2 --> REG
```
**Sources:** [IMSProg_programmer/spi_nor_flash.c:532-573](), [IMSProg_programmer/dialognandsr.cpp:94-98]()

## Security and OTP Handling
For chips supporting One-Time Programmable (OTP) regions or security registers, IMSProg uses specialized sequences. The `DialogSecurity` class manages these via `securCommands` structures that map manufacturer-specific opcodes (e.g., Winbond vs. EON) to the `SPI_CONTROLLER` API [IMSProg_programmer/dialogsecurity.cpp:41-85]().

**Sources:** [IMSProg_programmer/dialogsecurity.cpp:41-85](), [IMSProg_programmer/spi_nor_flash.c:193-222]()

---

