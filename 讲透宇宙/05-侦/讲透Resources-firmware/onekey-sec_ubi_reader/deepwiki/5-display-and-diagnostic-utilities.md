<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/ubi_reader · page 5 Display and Diagnostic Utilities · fetched 2026-11-16 -->

# Display and Diagnostic Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ubireader/ubi/defines.py](ubireader/ubi/defines.py)
- [ubireader/ubi/display.py](ubireader/ubi/display.py)
- [ubireader/ubi/volume.py](ubireader/ubi/volume.py)
- [ubireader/ubifs/display.py](ubireader/ubifs/display.py)

</details>



The `ubi_reader` toolkit provides a comprehensive set of display modules designed to translate raw binary structures into human-readable diagnostic information. These utilities are divided into two primary layers: the **UBI layer**, which focuses on physical and logical block management, and the **UBIFS layer**, which details the filesystem's internal B-tree nodes and metadata.

These formatting functions are primarily utilized by the `ubireader_display_info` and `ubireader_display_blocks` CLI tools to provide deep visibility into corrupted or healthy images.

### System Visualization: Display Logic Flow

The following diagram illustrates how the display utilities bridge the gap between the raw data entities and the formatted diagnostic output.

**Display Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Physical Block Info"]
        B["Volume Metadata"]
        C["Filesystem Nodes"]
    end

    subgraph "Code Entity Space (ubireader/)"
        direction LR
        D["ubi/display.py: block()"]
        E["ubi/display.py: vol_rec()"]
        F["ubifs/display.py: common_hdr()"]
        G["ubifs/display.py: sb_node()"]
    end

    A --> D
    B --> E
    C --> F
    C --> G

    D --> H["CLI: ubireader_display_blocks"]
    E --> I["CLI: ubireader_display_info"]
    F --> I
    G --> I
```
Sources: [ubireader/ubi/display.py:73-104](), [ubireader/ubifs/display.py:35-75]()

---

## UBI Display Functions

The UBI display module in `ubireader/ubi/display.py` is responsible for rendering the structure of the Unsorted Block Images layer. It handles the formatting of headers that define the physical layout of the flash media.

Key capabilities include:
*   **Block Metadata**: Detailed output of Erase Counter (EC) and Volume Identifier (VID) headers via `ec_hdr()` and `vid_hdr()` [ubireader/ubi/display.py:107-142]().
*   **Volume Records**: Formatting of `vtbl_recs` (Volume Table Records) which define volume names, types (static vs dynamic), and alignment [ubireader/ubi/display.py:145-170]().
*   **Image Summaries**: High-level overview of PEB (Physical Erase Block) ranges and image sequence numbers [ubireader/ubi/display.py:47-54]().

For a detailed breakdown of UBI formatting and header decoding, see **[UBI Display Functions](#5.1)**.

### UBI Display Architecture
```mermaid
classDiagram
    class UBIDisplay {
        +ubi(ubi_obj)
        +image(image_obj)
        +volume(volume_obj)
        +block(block_obj)
    }
    class HeaderFormatters {
        +ec_hdr(ec_hdr_obj)
        +vid_hdr(vid_hdr_obj)
        +vol_rec(vtbl_rec_obj)
    }
    UBIDisplay ..> HeaderFormatters : uses
```
Sources: [ubireader/ubi/display.py:32-170]()

---

## UBIFS Display Functions

The UBIFS display module in `ubireader/ubifs/display.py` provides diagnostics for the filesystem layer. Since UBIFS is a wandering tree filesystem, these functions are critical for verifying the integrity of the B-tree nodes.

Key capabilities include:
*   **Node Formatting**: Specific formatters for every UBIFS node type, including `sb_node` (Superblock), `mst_node` (Master), `ino_node` (Inode), and `dent_node` (Directory Entry) [ubireader/ubifs/display.py:50-164]().
*   **Flag Decoding**: Translation of bitwise flags into human-readable strings using `PRINT_UBIFS_FLGS` and `PRINT_UBIFS_MST` constants [ubireader/ubifs/display.py:62-71, 88-97]().
*   **Error Reporting**: Automated inclusion of CRC errors or validation failures discovered during parsing [ubireader/ubifs/display.py:39-45]().

For technical details on how filesystem nodes are rendered and flag values are decoded, see **[UBIFS Display Functions](#5.2)**.

Sources: [ubireader/ubifs/display.py:22-22](), [ubireader/ubifs/display.py:78-100]()

---

## Diagnostic Utility Integration

The display modules are integrated directly into the core object models. For instance, the `ubi.volume.description` class provides a `display()` method that acts as a wrapper for the formatting logic in the display module [ubireader/ubi/volume.py:92-93]().

### Metadata Mapping Table

| Structure | Formatter Function | Source File |
| :--- | :--- | :--- |
| **EC Header** | `ec_hdr()` | `ubireader/ubi/display.py` |
| **VID Header** | `vid_hdr()` | `ubireader/ubi/display.py` |
| **Volume Record** | `vol_rec()` | `ubireader/ubi/display.py` |
| **Superblock Node** | `sb_node()` | `ubireader/ubifs/display.py` |
| **Master Node** | `mst_node()` | `ubireader/ubifs/display.py` |
| **Inode Node** | `ino_node()` | `ubireader/ubifs/display.py` |

Sources: [ubireader/ubi/display.py:107-170](), [ubireader/ubifs/display.py:50-164](), [ubireader/ubi/volume.py:92-93]()

---

