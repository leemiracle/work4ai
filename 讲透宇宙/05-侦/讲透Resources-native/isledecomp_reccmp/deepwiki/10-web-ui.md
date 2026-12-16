<!-- source: DeepWiki mcp.deepwiki.com · repo isledecomp/reccmp · page 10 Web UI · fetched 2026-11-16 -->

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/assets/components/listingTable.js](reccmp/assets/components/listingTable.js)
- [reccmp/assets/template.html](reccmp/assets/template.html)
- [webui/e2e/columnHeader.spec.js](webui/e2e/columnHeader.spec.js)
- [webui/e2e/diffRows.spec.js](webui/e2e/diffRows.spec.js)
- [webui/e2e/entityTable.spec.js](webui/e2e/entityTable.spec.js)
- [webui/e2e/searchBar.spec.js](webui/e2e/searchBar.spec.js)
- [webui/e2e/tableOption.spec.js](webui/e2e/tableOption.spec.js)
- [webui/package-lock.json](webui/package-lock.json)
- [webui/package.json](webui/package.json)
- [webui/testdata.json](webui/testdata.json)

</details>



The Web UI is an interactive, standalone HTML report viewer that allows users to explore decompilation progress, search for specific functions, and view assembly diffs. It is designed to be portable, functioning as a single HTML file that can be shared or hosted without a complex backend, utilizing an embedded JSON data payload and packed vanilla JavaScript assets [reccmp/assets/template.html:268-271]().

## System Architecture

The Web UI is built using a custom vanilla JavaScript component system and lightweight web components. Rather than relying on a heavy frontend framework, it uses standard DOM APIs and a centralized state management pattern.

### Report Generation Workflow
The process of generating the Web UI involves serializing comparison data into a JSON report and embedding it into an HTML template along with bundled JavaScript assets [reccmp/assets/template.html:268-271]().

1.  **Data Ingestion**: Comparison metrics and raw diff records are collated and serialized into a status report format.
2.  **Asset Bundling**: The `reccmp-pack` system processes JavaScript assets (such as `ListingTable` in `[reccmp/assets/components/listingTable.js:1-230]()`), stripping modules to ensure compatibility with standalone execution.
3.  **Template Rendering**: The final HTML report injects the serialized JSON data into `window.global_reccmp_report` [reccmp/assets/template.html:268-270]() and mounts the packed application scripts [reccmp/assets/template.html:271]().

### Component Assembly
The UI is composed of specialized custom elements and helper functions that react to state updates:

| Component / File | Responsibility |
| :--- | :--- |
| `ListingTable` (`[reccmp/assets/components/listingTable.js:152-202]()`) | Renders the main sortable table of compared functions and entities. |
| `template.html` (`[reccmp/assets/template.html:1-304]()`) | Provides the core HTML shell, CSS styling rules, and layout containers. |
| `testdata.json` (`[webui/testdata.json:1-209]()`) | Static fixture data used for testing UI rendering and interactions. |

**Web UI Data & Component Flow**
```mermaid
graph TD
    subgraph "Python / Build Space"
        R["ReccmpStatusReport"] --> S["Serialization Engine"]
        JS["JavaScript Assets\nreccmp/assets/components/listingTable.js"] --> P["reccmp-pack"]
        S --> H["write_html_report()\nreccmp/assets/template.html"]
        P --> H
    end

    subgraph "Browser Space (Code Entity Space)"
        H -->|"window.global_reccmp_report"| G["Global State Container"]
        G -->|"Entity Data"| LT["ListingTable\nclass ListingTable"]
        LT -->|"DOM Updates"| TR["HTMLTableRowElement\ncreateFuncRow()"]
        SB["Search & Filter Inputs"] -->|"Custom Events"| LT
    end
```
Sources: [reccmp/assets/template.html:1-304](), [reccmp/assets/components/listingTable.js:1-230]()

## JavaScript Component Architecture

The frontend follows a provider/state/events pattern where components communicate via custom DOM events. Code modularity is maintained during development using ES6 imports, which are subsequently bundled via `reccmp-pack` for standalone distribution.

For details, see [JavaScript Component Architecture](#10.1).

## End-to-End Testing with Playwright

The Web UI includes a comprehensive end-to-end (e2e) test suite located in the `webui/` directory [webui/package.json:1-17](). It uses **Playwright** to verify UI interactions, filtering options, search boxes, and diff expansions across multiple spec files:
*   `diffRows.spec.js`: Verifies expanding and collapsing function diff rows and stub messaging [webui/e2e/diffRows.spec.js:1-157]().
*   `searchBar.spec.js`: Tests filtering by name, address, and assembly content [webui/e2e/searchBar.spec.js:1-103]().
*   `tableOption.spec.js`: Tests table display options like hiding 100% matches or stubs [webui/e2e/tableOption.spec.js:1-91]().
*   `columnHeader.spec.js`: Validates column sorting inversion and indicators [webui/e2e/columnHeader.spec.js:1-71]().
*   `entityTable.spec.js`: Checks proper escaping of HTML characters in function names [webui/e2e/entityTable.spec.js:1-20]().

**Testing Pipeline**
```mermaid
graph LR
    TD["testdata.json\nwebui/testdata.json"] --> PW["Playwright Test Runner\nwebui/package.json"]
    PW --> S1["diffRows.spec.js"]
    PW --> S2["searchBar.spec.js"]
    PW --> S3["tableOption.spec.js"]
    PW --> S4["columnHeader.spec.js"]
    PW --> S5["entityTable.spec.js"]
```
Sources: [webui/package.json:1-17](), [webui/testdata.json:1-209](), [webui/e2e/diffRows.spec.js:1-157](), [webui/e2e/searchBar.spec.js:1-103](), [webui/e2e/tableOption.spec.js:1-91](), [webui/e2e/columnHeader.spec.js:1-71](), [webui/e2e/entityTable.spec.js:1-20]()

For details, see [End-to-End Testing with Playwright](#10.2).

---

