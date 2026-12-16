<!-- source: DeepWiki mcp.deepwiki.com · repo iOfficeAI/OfficeCLI · page 6 Help Schemas and Documentation System · fetched 2026-11-19 -->

# Help Schemas and Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/_schema.json](schemas/help/_schema.json)
- [schemas/help/docx/chart-axis.json](schemas/help/docx/chart-axis.json)
- [schemas/help/docx/chart-series.json](schemas/help/docx/chart-series.json)
- [schemas/help/docx/chart.json](schemas/help/docx/chart.json)
- [schemas/help/docx/raw.json](schemas/help/docx/raw.json)
- [schemas/help/pptx/animation.json](schemas/help/pptx/animation.json)
- [schemas/help/pptx/chart-axis.json](schemas/help/pptx/chart-axis.json)
- [schemas/help/pptx/chart-series.json](schemas/help/pptx/chart-series.json)
- [schemas/help/pptx/chart.json](schemas/help/pptx/chart.json)
- [schemas/help/pptx/raw.json](schemas/help/pptx/raw.json)
- [schemas/help/xlsx/chart-axis.json](schemas/help/xlsx/chart-axis.json)
- [schemas/help/xlsx/chart-series.json](schemas/help/xlsx/chart-series.json)
- [schemas/help/xlsx/chart.json](schemas/help/xlsx/chart.json)
- [schemas/help/xlsx/raw.json](schemas/help/xlsx/raw.json)
- [src/officecli/Help/SchemaHelpLoader.cs](src/officecli/Help/SchemaHelpLoader.cs)
- [src/officecli/Help/SchemaHelpRenderer.cs](src/officecli/Help/SchemaHelpRenderer.cs)

</details>



The Help Schemas and Documentation System is the self-describing metadata engine of OfficeCLI. It powers the built-in three-layer CLI help system by maintaining a comprehensive catalogue of 152 JSON schema files located in the `schemas/help/` directory. These schemas define document elements, operations (`add`, `set`, `get`, `query`, `remove`), path patterns, and property dictionaries across all supported formats (`docx`, `xlsx`, `pptx`).

For detailed technical specifications, see the child pages:
- [Schema Help Loader and Renderers](#6.1) — Covers `SchemaHelpLoader`, `SchemaHelpRenderer`, `SchemaHelpFlatRenderer`, the `_schema.json` meta-schema, shared-vs-format override resolution, and the `--output-schema-crc` parity check.
- [Element Schema Catalogue](#6.2) — Covers the per-format element schemas for `docx`, `pptx`, `xlsx`, and `_shared` definitions.

---

## 6.1 Schema Help Loading and Resolution

The help system resolves user-supplied format and element tokens at runtime using embedded assembly resources. `SchemaHelpLoader` handles format alias normalization (mapping tokens like `word` to `docx`, `excel` to `xlsx`, and `ppt` or `powerpoint` to `pptx`) and scans manifest resources to locate the appropriate JSON files [src/officecli/Help/SchemaHelpLoader.cs:13-75]().

Once a schema file is located, `SchemaHelpRenderer` and `SchemaHelpFlatRenderer` process the `JsonDocument` to produce either human-readable formatted text or raw JSON for programmatic inspection by AI agents and CLI wrappers [src/officecli/Help/SchemaHelpRenderer.cs:12-35]().

```mermaid
graph TD
    User["CLI User / AI Agent"] -->|"officecli help [format] [element]"| Dispatcher["Help Dispatcher"]
    Dispatcher -->|"IsKnownFormat()"| SchemaHelpLoader["SchemaHelpLoader.cs: SchemaHelpLoader"]
    SchemaHelpLoader -->|"NormalizeFormat()"| Manifest["Embedded Manifest Resources"]
    Manifest -->|"LoadSchema()"| Doc["JsonDocument (schemas/help/*)"]
    Doc -->|"RenderHuman() / RenderJson()"| Output["CLI Output Text / JSON"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class User,Dispatcher,SchemaHelpLoader,Manifest,Doc,Output default;
```
*Figure 6.1: High-level request flow from user command execution through `SchemaHelpLoader` to the rendering engine.*

Sources:
- `src/officecli/Help/SchemaHelpLoader.cs`
- `src/officecli/Help/SchemaHelpRenderer.cs`

---

## 6.2 Element Schema Catalogue and Shared Definitions

The schema catalogue comprises 152 JSON files structured hierarchically. At the root of the help schema directory lies `_schema.json`, which defines the meta-schema structure for all element definitions. Format-specific directories (`docx/`, `xlsx/`, `pptx/`) define element-level rules, while `_shared/` contains common mix-ins for entities like charts, tables, and text runs.

For example, chart elements span all three formats but share common property baselines while allowing format-specific overrides [schemas/help/pptx/chart.json:1-138](), [schemas/help/xlsx/chart.json:1-119](), [schemas/help/docx/chart.json:1-42](). Specialized subsystems—such as PowerPoint animations (`schemas/help/pptx/animation.json:1-110]()`) and chart series (`schemas/help/pptx/chart-series.json:1-48]()`, `schemas/help/xlsx/chart-series.json:1-52]()`)—document advanced mutation parameters and path requirements.

```mermaid
graph TD
    Meta["_schema.json (Meta-Schema)"] --> Shared["_shared/ (Common Mix-ins)"]
    Shared --> DocxShared["_shared/chart, _shared/chart-series"]
    Shared --> PptxShared["_shared/chart-axis"]
    
    Meta --> Pptx["pptx/ Directory"]
    Pptx --> PptxChart["chart.json"]
    Pptx --> PptxAnim["animation.json"]
    Pptx --> PptxSeries["chart-series.json"]

    Meta --> Xlsx["xlsx/ Directory"]
    Xlsx --> XlsxChart["chart.json"]
    Xlsx --> XlsxAxis["chart-axis.json"]

    Meta --> Docx["docx/ Directory"]
    Docx --> DocxChart["chart.json"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class Meta,Shared,DocxShared,PptxShared,Pptx,PptxChart,PptxAnim,PptxSeries,Xlsx,XlsxChart,XlsxAxis,Docx,DocxChart default;
```
*Figure 6.2: Structural hierarchy of help schemas connecting `_schema.json` and `_shared` modules to format-specific element definitions.*

Sources:
- `schemas/help/_schema.json`
- `schemas/help/pptx/chart.json`
- `schemas/help/xlsx/chart.json`
- `schemas/help/docx/chart.json`
- `schemas/help/pptx/animation.json`
- `schemas/help/pptx/chart-series.json`
- `schemas/help/xlsx/chart-series.json`
- `schemas/help/xlsx/chart-axis.json`
- `schemas/help/pptx/chart-axis.json`
- `schemas/help/docx/chart-axis.json`
- `schemas/help/docx/chart-series.json`

---

