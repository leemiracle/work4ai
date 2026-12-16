<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/x64dbg · page 9 Internationalization and Accessibility · fetched 2026-11-16 -->

# Internationalization and Accessibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gui/Src/Accessible/Accessible.cpp](src/gui/Src/Accessible/Accessible.cpp)
- [src/gui/Src/Accessible/Accessible.h](src/gui/Src/Accessible/Accessible.h)
- [src/gui/Src/Accessible/AccessibleDisassembly.cpp](src/gui/Src/Accessible/AccessibleDisassembly.cpp)
- [src/gui/Src/Accessible/AccessibleHexDump.cpp](src/gui/Src/Accessible/AccessibleHexDump.cpp)
- [src/gui/Src/Accessible/AccessibleRegistersView.h](src/gui/Src/Accessible/AccessibleRegistersView.h)

</details>



This page provides a high-level overview of the multi-language support (i18n) and accessibility subsystems in x64dbg. The localization framework relies on Qt's translation architecture, while screen reader accessibility is implemented via custom `QAccessibleInterface` adapters for custom-painted views.

For deep technical details, refer to the child pages:
- [Translation Workflow](#9.1)
- [Accessibility (Screen Reader Support)](#9.2)

---

## Internationalization (i18n)

The localization architecture uses Qt's `QTranslator` system, loading `.ts` source files and compiled `.qm` binaries based on the `Engine.Language` configuration setting. Translation templates are managed through batch scripts and integrated with Crowdin for community contributions, alongside the structured documentation tree located under `docs/`.

| Component | Role |
| :--- | :--- |
| `x64dbg.ts` | Base XML translation template containing all translatable strings. |
| `maketranslatetemplate.bat` | Build script used to regenerate translation templates from source files. |
| **Crowdin** | Platform utilized for external community localization workflows. |

For a complete guide on adding or updating languages, see [Translation Workflow](#9.1).

Sources: `[src/gui/Src/Accessible/Accessible.cpp:10-36]()`

---

## Accessibility (Screen Reader Support)

Because core components like disassembly, memory dumps, and registers are custom-painted widgets rather than standard controls, x64dbg implements a dedicated accessibility namespace with specialized `QAccessibleInterface` wrappers (`[src/gui/Src/Accessible/Accessible.cpp:10-36]()`, `[src/gui/Src/Accessible/AccessibleRegistersView.h:33-52]()`).

### Accessible View Hierarchy
The accessibility subsystem maps UI widgets to assistive technology clients (such as UI Automation on Windows, AT-SPI2 on Linux, and AXUIElement on macOS) using an interface factory pattern (`[src/gui/Src/Accessible/Accessible.cpp:10-36]()`).

**Diagram: Accessibility Factory Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        A["ScreenReaderUIA_AT-SPI_AXUIElement"]
    end

    subgraph "CodeEntitySpace_Accessible" ["Code Entity Space: src/gui/Src/Accessible"]
        factory["accessibleInterfaceFactory"]
        C["AccessibleDisassembly"]
        D["AccessibleHexDump"]
        E["AccessibleRegistersView"]
        F["AccessibleStdTable"]
        G["AccessibleTraceBrowser"]
    end

    subgraph "CodeEntitySpace_Widgets" ["GUI Widgets: src/gui/Src"]
        W1["Disassembly"]
        W2["HexDump"]
        W3["RegistersView"]
        W4["AbstractStdTable"]
        W5["TraceBrowser"]
    end

    A -- "Queries OS Bridge" --> factory
    factory -- "Instantiates" --> C
    factory -- "Instantiates" --> D
    factory -- "Instantiates" --> E
    factory -- "Instantiates" --> F
    factory -- "Instantiates" --> G

    C -- "Wraps" --> W1
    D -- "Wraps" --> W2
    E -- "Wraps" --> W3
    F -- "Wraps" --> W4
    G -- "Wraps" --> W5
```
Sources: `[src/gui/Src/Accessible/Accessible.cpp:10-36]()`, `[src/gui/Src/Accessible/AccessibleRegistersView.h:33-52]()`, `[src/gui/Src/Accessible/AccessibleHexDump.cpp:7-18]()`, `[src/gui/Src/Accessible/AccessibleDisassembly.cpp:15-30]()`

### Table and View Abstractions
The base table component `AbstractTableView` is exposed via accessible adapters, which construct virtual cells and structural headers to support screen readers. To maintain high performance with large memory and debugging datasets, visible bounds are constrained and cached.

**Diagram: Table Accessibility Structure**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        ATVQuery["AssistiveTableClientNavigation"]
    end

    subgraph "CodeEntitySpace_Widgets" ["Widget Layer: src/gui/Src/BasicView"]
        ATV["AbstractTableView"]
    end

    subgraph "CodeEntitySpace_Accessible" ["Accessibility Layer: src/gui/Src/Accessible"]
        AATV["AccessibleAbstractTableView"]
        AHex["AccessibleHexDump"]
        ADis["AccessibleDisassembly"]
    end

    ATVQuery -- "Requests Row_Col Data" --> AATV
    ATV -- "Supplies Model Data" --> AATV
    AATV -- "Subclasses" --> AHex
    AATV -- "Subclasses" --> ADis
    
    AHex -- "Retrieves Cell Content" --> ATV
    ADis -- "Inspects Instruction Buffer" --> ATV
```
Sources: `[src/gui/Src/Accessible/AccessibleHexDump.cpp:7-78]()`, `[src/gui/Src/Accessible/AccessibleDisassembly.cpp:15-135]()`

Testing and validation are automated across platforms using Python accessibility test suites that inspect element trees, scrolling behavior, and model synchronization.

For full implementation details, class hierarchies, and testing instructions, see [Accessibility (Screen Reader Support)](#9.2).

---

## Related Child Pages
- [Translation Workflow](#9.1) — Detailed guide on `.ts` files, Crowdin, localization scripts, and the `docs/` documentation tree.
- [Accessibility (Screen Reader Support)](#9.2) — Technical breakdown of `QAccessibleInterface` implementations, custom cell proxies (`AccessibleHexDump`, `AccessibleRegistersView`), and UIA script testing.

---

