<!-- source: DeepWiki mcp.deepwiki.com · repo bkerler/mtkclient · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtk.py](mtk.py)
- [mtkclient/Library/DA/xflash/xflash_lib.py](mtkclient/Library/DA/xflash/xflash_lib.py)
- [mtkclient/Library/DA/xmlflash/extension/v6.py](mtkclient/Library/DA/xmlflash/extension/v6.py)
- [mtkclient/Library/Exploit/exptools/aarch_tools.py](mtkclient/Library/Exploit/exptools/aarch_tools.py)
- [mtkclient/Library/Hardware/hwcrypto_sej.py](mtkclient/Library/Hardware/hwcrypto_sej.py)
- [mtkclient/config/brom_config.py](mtkclient/config/brom_config.py)
- [mtkclient/config/mtk_config.py](mtkclient/config/mtk_config.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides definitions and technical context for codebase-specific terms, hardware components, and exploitation jargon used within the `mtkclient` ecosystem.

## Core System Terms

### BROM (Boot ROM)
The read-only memory embedded in the MediaTek SoC containing the primary boot code. It is the first code to execute upon power-on. `mtkclient` communicates with BROM via a serial protocol over USB to perform initial handshakes and execute exploits.
*   **Implementation**: Handshake logic is found in `mtkclient/Library/mtk_preloader.py`.
*   **Sources**: [mtkclient/Library/mtk_preloader.py:155-180]()

### DA (Download Agent)
A secondary bootloader uploaded to the device's SRAM or DRAM by the BROM. The DA handles complex tasks like NAND/eMMC/UFS initialization and partition flashing. `mtkclient` supports several DA protocols: Legacy, XFlash, and XML.
*   **Implementation**: Protocol-specific logic is in `mtkclient/Library/DA/`.
*   **Sources**: [mtkclient/Library/DA/xflash/xflash_lib.py:28-60](), [mtkclient/Library/DA/xmlflash/xml_lib.py:84-111]()

### DAmodes
Enumeration of supported Download Agent protocol types used to determine the communication strategy.
*   `LEGACY` (3): Older chipsets using the PMT-based protocol.
*   `XFLASH` (5): Mid-range chipsets using the XFlash protocol.
*   `XML` (6): Modern chipsets using the XML-based communication protocol.
*   **Sources**: [mtkclient/config/brom_config.py:1-4](), [mtkclient/config/mtk_config.py:183-184]()

### hwcode & Chipconfig
`hwcode` is a 16-bit identifier (e.g., `0x6765`) retrieved from the device during handshake. `mtkclient` uses this code to look up a `Chipconfig` object in the hardware database (`hwconfig`), which defines register base addresses (Watchdog, UART, GCPU, SEJ) and DA capabilities.
*   **Sources**: [mtkclient/Library/mtk_preloader.py:174-194](), [mtkclient/config/mtk_config.py:194-201]()

---

## Security & Cryptography

### SBC (Secure Boot Check)
A hardware security feature where the BROM verifies the digital signature of the next boot stage (DA or Preloader). If SBC is enabled and no exploit is used, only MediaTek-signed binaries can be executed.
*   **Sources**: [mtkclient/mtk.py:40-40]()

### SLA (Service Level Authentication) & DAA (Download Agent Authentication)
Security challenges where the device requires a cryptographic signature from a remote server or local key to allow DA execution or sensitive flash operations.
*   **Implementation**: Handled via `generate_da_sla_signature` in XFlash.
*   **Sources**: [mtkclient/Library/DA/xflash/xflash_lib.py:14-14](), [mtkclient/Library/DA/xmlflash/xml_lib.py:25-25]()

### Hardware Crypto Engines (SEJ, HACC, DXCC)
*   **SEJ (Security Engine for JTAG)**: Handles encryption/decryption of keys and JTAG protection. Defined in `Sej` class.
*   **HACC (Hardware Accelerator for Crypto)**: Hardware block used for AES operations and hardware key derivation via registers like `HACC_AKEY0`.
*   **DXCC**: Modern CryptoCell-based engine found in newer SoCs.
*   **Sources**: [mtkclient/Library/Hardware/hwcrypto_sej.py:30-127](), [mtkclient/Library/Hardware/hwcrypto_sej.py:61-99](), [mtkclient/config/mtk_config.py:173-185]()

### RPMB (Replay Protected Memory Block)
A dedicated partition in eMMC/UFS storage used for secure data (e.g., rollback counters, keys). It requires a shared secret key programmed into the storage controller and the SoC. Errors in this area are handled by the extension libraries.
*   **Sources**: [mtkclient/Library/DA/xmlflash/extension/v6.py:27-36]()

---

## Exploits & Payloads

### Kamakiri, Carbonara, and Amonet
Code names for various BROM-level exploits used to bypass Secure Boot or execute unsigned code.
*   **Kamakiri**: Typically refers to a USB stack heap overflow exploit.
*   **Carbonara**: A specific exploit variant for newer chipsets.
*   **Sources**: [mtkclient/Library/DA/xflash/xflash_lib.py:69-80](), [mtkclient/Library/DA/xmlflash/xml_lib.py:26-28](), [mtkclient/mtk.py:85-86]()

### Heapbait & Hakujoudai
Specific payload/exploit techniques used in the `DAXML` protocol flow to gain execution.
*   **Sources**: [mtkclient/Library/DA/xmlflash/xml_lib.py:27-27]()

### Logic Flow: BROM to DA Extension
The following diagram illustrates the transition from the BROM environment to a patched DA with custom extensions using the `XmlFlashExt` class to hijack commands.

**System Transition Diagram**
```mermaid
graph TD
    subgraph "BROM_Space"
        A["mtk_preloader::Preloader"] --> B["Port::handshake()"]
        B --> C["GET_HW_CODE (0xFD)"]
        C --> D{"SBC/SLA Enabled?"}
    end

    subgraph "Exploit_Space"
        D -- "Yes" --> E["Kamakiri/Carbonara Exploit"]
        E --> F["Payload Execution"]
    end

    subgraph "DA_Space"
        F --> G["DAXFlash / DAXML Load"]
        G --> H["XmlFlashExt::patch_custom_command()"]
        H --> I["Custom CMD:CUSTOM (0x68000000)"]
    end

    D -- "No" --> G
```
*   **Sources**: [mtkclient/Library/mtk_preloader.py:142-179](), [mtkclient/Library/DA/xmlflash/extension/v6.py:63-130]()

---

## Storage & Partitioning

### PMT (Partition Management Table) & GPT (GUID Partition Table)
*   **PMT**: A legacy MediaTek-specific partition table format used in older devices.
*   **GPT**: The standard modern partition table format. `mtkclient` parses these to identify partition offsets via the `Partition` class.
*   **Sources**: [mtkclient/Library/DA/xflash/xflash_lib.py:61-61](), [mtkclient/Library/DA/xflash/xflash_lib.py:160-161](), [mtkclient/config/mtk_config.py:41-41]()

### EMI (External Memory Interface)
Settings required to initialize DRAM. Without correct EMI settings, the DA cannot access system RAM and is restricted to the much smaller SRAM.
*   **Sources**: [mtkclient/Library/DA/xmlflash/xml_lib.py:182-185]()

### seccfg & VBMeta
*   **seccfg**: A partition (or data structure) that stores the bootloader lock state (Locked/Unlocked). Supported versions include `SecCfgV3` and `SecCfgV4`.
*   **VBMeta**: Part of Android Verified Boot (AVB), containing hashes and signatures for other partitions.
*   **Sources**: [mtkclient/Library/DA/xmlflash/extension/v6.py:23-23]()

---

## Technical Mapping

### Code Entity to Concept Mapping
This diagram maps high-level concepts to the specific classes and files that implement them.

**Concept to Code Mapping**
```mermaid
classDiagram
    class BootProcess {
        mtk_preloader.py : Preloader
        mtk_da_handler.py : DaHandler
    }
    class Protocols {
        xflash_lib.py : DAXFlash
        xml_lib.py : DAXML
    }
    class Security {
        hwcrypto_sej.py : Sej
        v6.py : XmlFlashExt
        seccfg.py : SecCfgV3/V4
    }
    class Hardware {
        brom_config.py : Chipconfig
        mtk_config.py : MtkConfig
    }

    BootProcess --> Hardware : Uses hwcode
    Protocols --> Security : Authenticates (SLA)
    Protocols --> Hardware : Reads Chipconfig.damode
    Security --> Hardware : Accesses sej_base
```
*   **Sources**: [mtkclient/Library/mtk_preloader.py:39-122](), [mtkclient/Library/DA/xflash/xflash_lib.py:28-67](), [mtkclient/Library/Hardware/hwcrypto_sej.py:127-190](), [mtkclient/config/brom_config.py:194-200]()

### Miscellaneous Terms
*   **CQDMA**: Central Queue Direct Memory Access, often used for fast memory operations in payloads. [mtkclient/config/mtk_config.py:173-174]()
*   **MTEE (MediaTek Trusted Execution Environment)**: The secure world OS running on the SoC. [mtkclient/Library/Hardware/hwcrypto_sej.py:184-186]()
*   **OTP (One-Time Programmable)**: eFuse-based memory used for storing permanent hardware IDs and security keys. Handled by `get_otp` and `set_otp`. [mtkclient/config/mtk_config.py:119-130]()
*   **BMT (Bad Block Management Table)**: Used in NAND flash to map out physical defects. [mtkclient/config/mtk_config.py:46-48]()
*   **XFlash**: A protocol used by newer MediaTek DAs. The implementation in `DAXFlash` handles the packet magic `0xFEEEEEEF`. [mtkclient/Library/DA/xflash/xflash_lib.py:124-124]()