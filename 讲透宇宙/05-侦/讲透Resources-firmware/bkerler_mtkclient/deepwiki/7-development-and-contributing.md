<!-- source: DeepWiki mcp.deepwiki.com · repo bkerler/mtkclient · page 7 Development and Contributing · fetched 2026-11-16 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [mtk_api.py](mtk_api.py)
- [mtkclient/Library/DA/legacy/extension/legacy.py](mtkclient/Library/DA/legacy/extension/legacy.py)
- [mtkclient/Library/DA/mtk_daloader.py](mtkclient/Library/DA/mtk_daloader.py)
- [mtkclient/Library/DA/storage.py](mtkclient/Library/DA/storage.py)
- [mtkclient/Library/DA/xflash/extension/xflash.py](mtkclient/Library/DA/xflash/extension/xflash.py)
- [mtkclient/config/brom_config.py](mtkclient/config/brom_config.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides technical details for developers who want to contribute to the `mtkclient` project. It covers the repository structure, build system, licensing, and specialized tools used for MediaTek reverse engineering and protocol implementation.

## Repository Structure and Project Configuration

The project uses a modern Python structure managed by `hatchling` [pyproject.toml:1-3](). It includes several non-Python components such as C-based payloads, pre-compiled binary loaders, and platform-specific drivers.

### Key Development Files

| File/Directory | Purpose |
|----------------|---------|
| `pyproject.toml` | Main project metadata, dependencies, and build configuration [pyproject.toml:5-45]() |
| `uv.lock` | Locked dependency versions for reproducible environments [uv.lock:1-40]() |
| `mtkclient/` | Core Python package containing the logic for BROM, DA, and Flash protocols |
| `mtkclient/Loader/` | Binary Download Agents (DA) and Preloaders used during device initialization [pyproject.toml:48-49]() |
| `mtkclient/payloads/` | Compiled stage1/stage2 exploit payloads [pyproject.toml:50-50]() |
| `mtkclient/Library/DA/` | Protocol implementations for `DALegacy`, `DAXFlash`, and `DAXML` [mtkclient/Library/DA/mtk_daloader.py:10-17]() |
| `Tools/` | Developer utility scripts for parsing and conversion [pyproject.toml:57-58]() |

**Code-to-Entity Mapping: Build and Distribution**

```mermaid
graph TD
    subgraph "Build_System_hatchling"
        PYPROJ["pyproject.toml"]
        HATCH["hatchling.build"]
    end

    subgraph "Core_Components"
        MTK_PY["mtkclient/mtk.py"]
        GUI_PY["mtkclient/mtk_gui.py"]
        STAGE2_PY["mtkclient/stage2.py"]
        API_PY["mtk_api.py"]
    end

    subgraph "Binary_Assets"
        LOADERS["mtkclient/Loader/*.bin"]
        PAYLOADS["mtkclient/payloads/*.bin"]
        DLLS["mtkclient/Windows/*.dll"]
    end

    PYPROJ -- "defines_scripts" --> MTK_PY
    PYPROJ -- "defines_scripts" --> GUI_PY
    PYPROJ -- "includes" --> LOADERS
    PYPROJ -- "includes" --> PAYLOADS
    
    MTK_PY -- "entry_point" --> MTK_MAIN["mtkclient.mtk:main"]
    GUI_PY -- "entry_point" --> GUI_MAIN["mtkclient.mtk_gui:main"]
    API_PY -- "uses" --> DA_HANDLER["mtkclient.Library.DA.mtk_da_handler:DaHandler"]
```

Sources: [pyproject.toml:1-64](), [uv.lock:25-40](), [mtk_api.py:6-9]()

## Developer Tools (`Tools/` directory)

The `Tools/` directory contains specialized utilities for developers working on adding support for new chipsets or analyzing MediaTek binaries. These are integrated into the environment via `project.scripts` [pyproject.toml:37-41]().

### `da_parser.py`
Used to parse Download Agent (DA) binaries to extract metadata, supported chipsets, and internal configurations. It is registered as a command-line script `da_parser` [pyproject.toml:40-40]().

### `brom_to_offs.py`
A utility to convert BROM dumps or addresses into offsets, useful when developing new exploits or analyzing BootROM behavior. Registered as `brom_to_offs` [pyproject.toml:41-41]().

Sources: [pyproject.toml:37-41](), [pyproject.toml:57-58]()

## Protocol and Extension Development

The project allows extending the functionality of Download Agents through binary patching. This is handled by extension classes that modify DA behavior in-memory.

### DA Extension Logic
*   **`LegacyExt`**: Handles patching `DA2` for older chipsets to enable custom memory reading [mtkclient/Library/DA/legacy/extension/legacy.py:46-82](). It looks for specific byte patterns to inject `LCmd.CUSTOM_READ` (0x29) and `LCmd.CUSTOM_WRITE` (0x2A) handlers [mtkclient/Library/DA/legacy/extension/legacy.py:17-21]().
*   **`XFlashExt`**: Implements custom commands for modern chipsets, such as `CUSTOM_RPMB_READ` (0x0F0009) and `CUSTOM_SEJ_HW` (0x0F000B) [mtkclient/Library/DA/xflash/extension/xflash.py:21-33](). It patches the DA to redirect `devctrl` calls to a custom `da_x.bin` payload [mtkclient/Library/DA/xflash/extension/xflash.py:73-81]().

**Code Entity Mapping: DA Extension and Storage**

```mermaid
graph TD
    subgraph "DA_Management"
        DALOADER["mtkclient.Library.DA.mtk_daloader:DAloader"]
        DACONFIG["mtkclient.Library.DA.daconfig:DAconfig"]
    end

    subgraph "Extensions"
        LEXT["mtkclient.Library.DA.legacy.extension.legacy:LegacyExt"]
        XEXT["mtkclient.Library.DA.xflash.extension.xflash:XFlashExt"]
        XMLEXT["mtkclient.Library.DA.xmlflash.extension.v6:XmlFlashExt"]
    end

    subgraph "Storage_Abstraction"
        STORAGE["mtkclient.Library.DA.storage:Storage"]
        DA_STORAGE["mtkclient.Library.DA.storage:DaStorage"]
        EMMC_PART["mtkclient.Library.DA.storage:EmmcPartitionType"]
    end

    DALOADER -- "initializes" --> DACONFIG
    DALOADER -- "uses" --> LEXT
    DALOADER -- "uses" --> XEXT
    DALOADER -- "uses" --> XMLEXT
    STORAGE -- "maps" --> DA_STORAGE
    STORAGE -- "identifies" --> EMMC_PART
```

Sources: [mtkclient/Library/DA/mtk_daloader.py:25-47](), [mtkclient/Library/DA/storage.py:8-42](), [mtkclient/Library/DA/xflash/extension/xflash.py:48-72]()

## Licensing and Maintenance

### License
The project is licensed under the **GNU General Public License v3 (GPLv3)** [LICENSE:1-28](). This is a copyleft license that ensures the software remains free for all users and requires that any modified versions also be released under the same license [LICENSE:10-20]().

### Maintenance
The project is maintained by **Bjoern Kerler** [pyproject.toml:8-10]().
*   **Issues**: Tracked at [https://github.com/bkerler/mtkclient/issues](https://github.com/bkerler/mtkclient/issues) [pyproject.toml:35-35]().
*   **Dependencies**: Managed via `pyproject.toml`, requiring Python >= 3.8 and libraries like `pyusb`, `pycryptodome`, and `pyside6` [pyproject.toml:14-24]().

Sources: [LICENSE:1-62](), [pyproject.toml:5-35]()

## Adding New Chipsets

To add support for a new chipset, developers typically need to update the hardware configuration database and protocol selectors.

1.  **Defining eFuse Layouts**: Adding the chipset's `hwcode` to the `Efuse` class in `mtkclient/config/brom_config.py` and mapping the base addresses for fuses [mtkclient/config/brom_config.py:7-20]().
2.  **Specifying DA Modes**: Determining if the chip uses `LEGACY` (3), `XFLASH` (5), or `XML` (6) protocols [mtkclient/config/brom_config.py:1-4]().
3.  **Hash Verification**: Ensuring the DA loader can verify the integrity of DA2 by calculating MD5, SHA1, or SHA256 hashes at specific offsets [mtkclient/Library/DA/mtk_daloader.py:124-138]().

**Code Entity Mapping: Chipset Configuration**

| Code Entity | File | Role |
|-------------|------|------|
| `DAmodes` | `mtkclient/config/brom_config.py` | Defines protocol generations (LEGACY=3, XFLASH=5, XML=6) [mtkclient/config/brom_config.py:1-4]() |
| `Efuse` | `mtkclient/config/brom_config.py` | Maps hardware-specific eFuse register addresses by `hwcode` [mtkclient/config/brom_config.py:7-12]() |
| `hwcode` | Various | Hexadecimal identifier (e.g., `0x6570`, `0x1209`) used to switch logic [mtkclient/config/brom_config.py:13-21]() |
| `StorageType` | `mtkclient/Library/DA/storage.py` | Enumerates hardware storage types (NOR, NAND, EMMC, UFS) [mtkclient/Library/DA/storage.py:8-14]() |

Sources: [mtkclient/config/brom_config.py:1-100](), [mtkclient/Library/DA/storage.py:8-14](), [mtkclient/Library/DA/mtk_daloader.py:83-99]()

---

