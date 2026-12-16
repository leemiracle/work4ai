<!-- source: DeepWiki mcp.deepwiki.com · repo bigbigmdm/IMSProg · page 7 Documentation and Assets · fetched 2026-11-16 -->

# Documentation and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_database_update/other/IMSProg_database_update.1.gz](IMSProg_database_update/other/IMSProg_database_update.1.gz)
- [IMSProg_editor/other/IMSProg_editor.1.gz](IMSProg_editor/other/IMSProg_editor.1.gz)
- [IMSProg_editor/other/IMSProg_editor.desktop](IMSProg_editor/other/IMSProg_editor.desktop)
- [IMSProg_programmer/other/IMSProg.1.gz](IMSProg_programmer/other/IMSProg.1.gz)
- [IMSProg_programmer/other/IMSProg.desktop](IMSProg_programmer/other/IMSProg.desktop)
- [img/IMSProg.png](img/IMSProg.png)
- [img/IMSProg_1.png](img/IMSProg_1.png)
- [img/bbm_chip_scan_en.png](img/bbm_chip_scan_en.png)
- [img/bbm_settings_en.png](img/bbm_settings_en.png)
- [img/ch347_v1_1_150.png](img/ch347_v1_1_150.png)
- [img/logo_IMSProg.svg](img/logo_IMSProg.svg)
- [img/sr0_en.png](img/sr0_en.png)
- [img/sr_nand_en.png](img/sr_nand_en.png)

</details>



This page provides an overview of the non-code resources that support the IMSProg project, including end-user documentation (man pages), system integration files, and the extensive library of image assets used for hardware wiring and the graphical user interface.

## System Integration and Help
IMSProg is designed to integrate seamlessly into Linux desktop environments. This integration is handled through standard `.desktop` files, AppStream metadata, and manual pages that provide command-line usage instructions.

The project provides three distinct entry points for users:
*   **IMSProg**: The main programmer interface.
*   **IMSProg_editor**: The database management utility. [IMSProg_editor/other/IMSProg_editor.desktop:1-43]()
*   **IMSProg_database_update**: The automated synchronization tool for chip definitions.

For a detailed breakdown of desktop entry keys, icon paths, and man page syntax, see **[Man Pages and Desktop Integration](#7.1)**.

### Application Metadata
The desktop files define localization for various languages, ensuring that the applications appear correctly in system menus across different locales. For example, `IMSProg_editor.desktop` includes translated comments for English, Russian, Spanish, German, and several others. [IMSProg_editor/other/IMSProg_editor.desktop:11-21]()

**Sources:**
* [IMSProg_editor/other/IMSProg_editor.desktop]()
* [IMSProg_programmer/other/IMSProg.desktop]()
* [IMSProg_programmer/other/IMSProg.1.gz]()
* [IMSProg_editor/other/IMSProg_editor.1.gz]()
* [IMSProg_database_update/other/IMSProg_database_update.1.gz]()

---

## Visual Assets and Hardware Documentation
The `img/` directories contain the visual identity of the project and essential technical diagrams. These assets are divided into three categories:

1.  **UI Components**: High-resolution icons (64x64 PNGs) and SVG logos [img/logo_IMSProg.svg:1-43]() used within the Qt applications and for desktop launchers. [IMSProg_programmer/other/IMSProg.desktop:5-6]()
2.  **Documentation Screenshots**: Images demonstrating application features like the Bad Block Management (BBM) settings [img/bbm_settings_en.png]() and the Status Register editor [img/sr0_en.png]().
3.  **Hardware Wiring Diagrams**: Technical illustrations showing how to connect various programmers (CH341A, CH347T, FT232H) to different memory chips (SPI, I2C, MicroWire).

For a complete catalog of these assets and high-level descriptions of the wiring requirements, see **[Image Assets and Wiring Diagrams](#7.2)**.

### Component Relationship Diagram
This diagram illustrates how documentation assets and system files link the compiled binaries to the end-user environment.

**Documentation to System Mapping**
```mermaid
graph TD
    subgraph "Filesystem Space"
        BIN_PROG["/usr/bin/IMSProg"]
        BIN_EDIT["/usr/bin/IMSProg_editor"]
        ICON_PROG["/usr/share/pixmaps/IMSProg64.png"]
        ICON_EDIT["/usr/share/pixmaps/chipEdit64.png"]
    end

    subgraph "Integration Assets"
        DESK_PROG["IMSProg.desktop"]
        DESK_EDIT["IMSProg_editor.desktop"]
        MAN_PROG["IMSProg.1.gz"]
    end

    DESK_PROG -- "Exec" --> BIN_PROG
    DESK_PROG -- "Icon" --> ICON_PROG
    DESK_EDIT -- "Exec" --> BIN_EDIT
    DESK_EDIT -- "Icon" --> ICON_EDIT
    MAN_PROG -- "Documents" --> BIN_PROG
```
**Sources:**
* [IMSProg_programmer/other/IMSProg.desktop:1-7]()
* [IMSProg_editor/other/IMSProg_editor.desktop:1-7]()

---

## UI Documentation Assets
The following diagram maps specific image assets to the UI logic they document within the application codebase.

**UI Feature to Asset Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        DialogBBM["DialogBBM Class"]
        DialogSR["DialogSR Class"]
        MainWindow["MainWindow (Detect)"]
    end

    subgraph "Image Assets"
        BBM_IMG["bbm_settings_en.png"]
        SR_IMG["sr0_en.png"]
        SCAN_IMG["bbm_chip_scan_en.png"]
    end

    DialogBBM -- "Visual Documentation" --> BBM_IMG
    DialogSR -- "Status Register View" --> SR_IMG
    MainWindow -- "Chip Detection UI" --> SCAN_IMG
```
**Sources:**
* [img/bbm_settings_en.png]()
* [img/sr0_en.png]()
* [img/bbm_chip_scan_en.png]()

---

## Summary of Resources

| Resource Type | Location | Purpose |
| :--- | :--- | :--- |
| **Desktop Launchers** | `IMSProg_*/other/*.desktop` | System menu integration and MIME type handling. |
| **Man Pages** | `IMSProg_*/other/*.1.gz` | Command-line help and parameter definitions. |
| **Application Icons** | `img/*.png` | Visual representation in UI and taskbars. |
| **Logos** | `img/*.svg` | Scalable graphics for READMEs and About dialogs. |
| **Wiring Diagrams** | `IMSProg_programmer/img/` | Instructions for physical chip-to-programmer connections. |

**Sources:**
* [IMSProg_programmer/other/IMSProg.desktop]()
* [IMSProg_programmer/other/IMSProg.1.gz]()
* [img/logo_IMSProg.svg]()
* [img/IMSProg.png]()

---

