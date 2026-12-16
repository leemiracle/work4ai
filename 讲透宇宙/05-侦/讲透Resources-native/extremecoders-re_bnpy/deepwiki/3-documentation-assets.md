<!-- source: DeepWiki mcp.deepwiki.com · repo extremecoders-re/bnpy · page 3 Documentation Assets · fetched 2026-11-16 -->

# Documentation Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/1.png](images/1.png)
- [images/2.png](images/2.png)

</details>



The purpose of this section is to provide a high-level overview of the visual assets located in the `images/` directory [images/1.png:1-1] and [images/2.png:1-1]. These assets serve as documentation references illustrating how `bnpy` renders disassembled Python 2.7 bytecode within the Binary Ninja user interface.

As a parent page, this document outlines the available screenshots at a conceptual level. For detailed breakdowns of what each asset portrays and how it is integrated into project documentation, refer to the child pages:
- For the control flow graph representation, see [Graph View Screenshot](#3.1).
- For the sequential instruction listing, see [Linear View Screenshot](#3.2).

## Documentation Asset Mapping

The following diagram illustrates how documentation references and UI rendering outputs connect the `images/` assets with Binary Ninja's core views.

```mermaid
graph TD
    Readme["README.md"] --> Img1["images/1.png"]
    Readme --> Img2["images/2.png"]
    Img1 --> GraphView["BinaryNinjaGraphView"]
    Img2 --> LinearView["BinaryNinjaLinearView"]
    PythonArch["Python(Architecture)"] --> GraphView
    PythonArch --> LinearView
```
Sources: `images/1.png:1-34`, `images/2.png:1-21`

## Overview of Visual Artifacts

The repository maintains specific visual records to demonstrate the correctness and usability of the `Python(Architecture)` plugin implementation. These images provide immediate visual validation of instruction decoding, basic block construction, and control flow edge generation.

### Pipeline and Rendering Flow

```mermaid
graph LR
    Bytecode["CoCodeBinary"] --> Arch["Python(Architecture)"]
    Arch --> BNUI["BinaryNinjaUI"]
    BNUI --> GraphShot["images/1.png"]
    BNUI --> LinearShot["images/2.png"]
```
Sources: `images/1.png:1-1`, `images/2.png:1-1`

### Graph View Asset
The `images/1.png` asset captures the control flow graph view of a processed Python code object. For details, see [Graph View Screenshot](#3.1).
Sources: `images/1.png:1-34`

### Linear View Asset
The `images/2.png` asset captures the linear disassembly layout, showcasing instruction tokens and operand formatting. For details, see [Linear View Screenshot](#3.2).
Sources: `images/2.png:1-21`

---

