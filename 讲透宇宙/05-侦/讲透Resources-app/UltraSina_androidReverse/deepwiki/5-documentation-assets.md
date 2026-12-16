<!-- source: DeepWiki mcp.deepwiki.com · repo UltraSina/androidReverse · page 5 Documentation Assets · fetched 2026-11-16 -->

# Documentation Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots/placeholder_dashboard.png](docs/screenshots/placeholder_dashboard.png)

</details>



## Purpose and Scope
This page provides an overview of the `docs/` directory structure within the `androidReverse` repository, detailing how visual assets and screenshots are organized, referenced from the main `README.md`, and maintained. As a parent documentation page, it outlines high-level asset management strategies while delegating specific inventories and technical metadata conventions to its child pages.

For granular inventories of screenshot placeholders, see [Screenshot Catalog](#5.1). For file naming rules, relative path conventions, and embedded color profile metadata, see [Asset Conventions & Metadata](#5.2).

---

## README Visual References & Documentation Tree
The repository maintains its visual documentation inside the `docs/` hierarchy, serving markdown references in the root `README.md`. These assets illustrate key functional modules—such as the dashboard, Smali editor, control flow graphs (CFG), and deep memory search utilities—without bloating the core source tree.

```mermaid
graph TD
    A["README.md"] --> B["docs/screenshots/placeholder_dashboard.png"]
    A --> C["docs/screenshots/placeholder_smali.png"]
    A --> D["docs/screenshots/placeholder_cfg.png"]
    A --> E["docs/screenshots/placeholder_callgraph.png"]
    A --> F["docs/screenshots/placeholder_xml.png"]
    A --> G["docs/screenshots/placeholder_notebook.png"]
```
*Diagram 1: Mapping of root README references to visual asset files inside the documentation directory.*

Sources: `docs/screenshots/placeholder_dashboard.png:1-19`

---

## Asset Management & Capture Pipeline
Visual assets in the repository follow strict preservation of capture parameters, including embedded EXIF properties and Display P3 color profiles generated during on-device testing (`Android BP2A.250605.031.A3`). 

```mermaid
graph TD
    H["AndroidDeviceCapture"] --> I["DisplayP3ColorSpace"]
    I --> J["EXIFMetadataExtraction"]
    J --> K["docs/screenshots/placeholder_dashboard.png"]
```
*Diagram 2: Flow of raw screen captures containing ICC profiles and EXIF metadata into the repository asset tree.*

Sources: `docs/screenshots/placeholder_dashboard.png:1-3`

---

## Summary of Child Documentation

- **Screenshot Catalog**: Inventory of all `docs/screenshots/` placeholder images, their corresponding UI components (dashboard, Smali, CFG, callgraph, XML, notebook), and table placements within the root `README.md`. For details, see [Screenshot Catalog](#5.1).
- **Asset Conventions & Metadata**: Guidelines for adding or replacing screenshots, including naming schemes, relative path resolution, embedded EXIF/ICC (Display P3) metadata preservation, and repository size management. For details, see [Asset Conventions & Metadata](#5.2).

---

