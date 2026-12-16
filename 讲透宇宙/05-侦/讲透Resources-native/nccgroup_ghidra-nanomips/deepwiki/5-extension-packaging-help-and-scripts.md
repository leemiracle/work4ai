<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/ghidra-nanomips · page 5 Extension Packaging, Help and Scripts · fetched 2026-11-16 -->

# Extension Packaging, Help and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module.manifest](Module.manifest)
- [extension.properties](extension.properties)
- [src/main/help/help/TOC_Source.xml](src/main/help/help/TOC_Source.xml)

</details>



## Purpose and Scope

This page provides a high-level overview of the packaging configuration, help system integration, automation scripts, and test layout for the `ghidra-nanomips` extension module. Ghidra extensions bundle processor modules, data types, and auxiliary scripts into a distributable format governed by metadata properties and manifest files. 

For deep technical details on specific components, refer to the child pages:
- For help topics and XML configuration, see [Help Documentation](#5.1).
- For script directories and test layout, see [Scripts and Tests](#5.2).

Sources:
- `extension.properties` [extension.properties:1-5]()
- `Module.manifest` [Module.manifest:1-1]()
- `src/main/help/help/TOC_Source.xml` [src/main/help/help/TOC_Source.xml:1-57]()

---

## Extension Metadata and Packaging

Ghidra extensions require specific configuration properties to be recognized by the Ghidra extension loading mechanism and build system. The module metadata is defined via property key-value pairs and module manifests.

- `extension.properties`: Defines the core extension attributes including its display name (`nanoMIPS`), description, authors (`James Chambers & Robert Herrera`), creation date, and version template `[extension.properties:1-6]`.
- `Module.manifest`: Acts as an empty or declarative manifest file used by the Ghidra build system to specify extension dependencies, bundled jar files, or native libraries if required `[Module.manifest:1-1]`.

```mermaid
graph TD
    A["Extension Packaging Root"] --> B["extension.properties"]
    A --> C["Module.manifest"]
    B --> D["name=nanoMIPS"]
    B --> E["description=nanoMIPS_ISA_module"]
    B --> F["author=James_Chambers_&_Robert_Herrera"]
    C --> G["Bundled_Dependencies"]

    sub5["Code Entity Space"]
    style sub5 fill:none,stroke:#000,stroke-dasharray:5 5
```
Sources:
- `extension.properties` [extension.properties:1-5]()
- `Module.manifest` [Module.manifest:1-1]()

---

## Help System Integration

The `ghidra-nanomips` module integrates with the Ghidra help framework to supply user documentation directly inside the Ghidra GUI. The framework relies on XML table of contents mapping files (`TOC_Source.xml`) to merge module-specific HTML help files into the master Ghidra help tree.

For comprehensive details on configuring table-of-contents nodes and writing documentation topics, see [Help Documentation](#5.1).

```mermaid
graph TD
    H["Ghidra Help System"] --> I["src/main/help/help/TOC_Source.xml"]
    I --> J["tocroot"]
    J --> K["tocref / tocdef Elements"]
    K --> L["help.html Topics"]

    sub6["Code Entity Space"]
    style sub6 fill:none,stroke:#000,stroke-dasharray:5 5
```
Sources:
- `src/main/help/help/TOC_Source.xml` [src/main/help/help/TOC_Source.xml:1-57]()

---

## Scripts and Test Placeholders

Auxiliary utilities, developer scripts, and automated test stubs reside in dedicated directories outside the core SLEIGH language specification files. These components support module development, verification, and interactive analysis tasks within Ghidra.

For detailed breakdowns of script organization and test layout conventions, see [Scripts and Tests](#5.2).

Sources:
- `extension.properties` [extension.properties:1-5]()

---

