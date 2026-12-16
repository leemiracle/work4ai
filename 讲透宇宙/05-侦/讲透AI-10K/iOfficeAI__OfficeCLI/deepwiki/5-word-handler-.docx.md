<!-- source: DeepWiki mcp.deepwiki.com · repo iOfficeAI/OfficeCLI · page 5 Word Handler (.docx) · fetched 2026-11-19 -->

# Word Handler (.docx)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/docx/picture.json](schemas/help/docx/picture.json)
- [schemas/help/docx/revision.json](schemas/help/docx/revision.json)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Table.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Table.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.AuxParts.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.AuxParts.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.AuxParts.cs](src/officecli/Handlers/Word/WordBatchEmitter.AuxParts.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs](src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.Resources.cs](src/officecli/Handlers/Word/WordBatchEmitter.Resources.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.Table.cs](src/officecli/Handlers/Word/WordBatchEmitter.Table.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.cs](src/officecli/Handlers/Word/WordBatchEmitter.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Media.cs](src/officecli/Handlers/Word/WordHandler.Add.Media.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Misc.cs](src/officecli/Handlers/Word/WordHandler.Add.Misc.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Table.cs](src/officecli/Handlers/Word/WordHandler.Add.Table.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Text.cs](src/officecli/Handlers/Word/WordHandler.Add.Text.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.cs](src/officecli/Handlers/Word/WordHandler.Add.cs)
- [src/officecli/Handlers/Word/WordHandler.Helpers.cs](src/officecli/Handlers/Word/WordHandler.Helpers.cs)
- [src/officecli/Handlers/Word/WordHandler.ImageHelpers.cs](src/officecli/Handlers/Word/WordHandler.ImageHelpers.cs)
- [src/officecli/Handlers/Word/WordHandler.Navigation.cs](src/officecli/Handlers/Word/WordHandler.Navigation.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.Element.cs](src/officecli/Handlers/Word/WordHandler.Set.Element.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.Revision.cs](src/officecli/Handlers/Word/WordHandler.Set.Revision.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.cs](src/officecli/Handlers/Word/WordHandler.Set.cs)
- [src/officecli/Handlers/WordHandler.cs](src/officecli/Handlers/WordHandler.cs)

</details>



The `WordHandler` is a partial-class system implementing the `IDocumentHandler` interface (`[src/officecli/Handlers/WordHandler.cs:11-12]()`) to manage Microsoft Word `.docx` documents. It provides comprehensive support for querying, navigating, and mutating document structures based on an XPath-like path addressing scheme. The handler translates high-level CLI and API commands into precise OpenXML element operations, covering paragraphs, tables, styles, headers/footers, and advanced Word-specific features.

---

### Architecture Overview

The `WordHandler` implementation is partitioned across multiple partial class files, each responsible for a distinct subsystem of the document lifecycle:

| File | Responsibility |
| :--- | :--- |
| `WordHandler.Navigation.cs` | Implements document path parsing, element resolution, and tree navigation. Includes performance caches for paragraph indexing [src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-24](). |
| `WordHandler.Query.cs` | Implements the `Get()` and `Query()` APIs to build and return `DocumentNode` representations and handle binary extractions. |
| `WordHandler.Add.cs` | Core logic for inserting new elements, handling positional insert flags (`--before`, `--after`) and indexing [src/officecli/Handlers/Word/WordHandler.Add.cs:18-54](). |
| `WordHandler.Set.cs` | Entry point for updating element properties, find-and-replace, and revision tracking dispatch [src/officecli/Handlers/Word/WordHandler.Set.cs:70-125](). |
| `WordHandler.Helpers.cs` | Internal utilities for unit conversion (twips, EMUs), BCP-47 language validation, and host part relationship resolution [src/officecli/Handlers/Word/WordHandler.Helpers.cs:19-79](). |
| `WordHandler.Add.Text.cs` | Specialized logic for adding paragraphs and rich text runs, including newline normalization and style resolution [src/officecli/Handlers/Word/WordHandler.Add.Text.cs:13-74](). |
| `WordHandler.Add.Table.cs` | Advanced table construction supporting default border seeding, grid parsing, and cell properties [src/officecli/Handlers/Word/WordHandler.Add.Table.cs:45-126](). |
| `WordHandler.Add.Misc.cs` | Methods for inserting comments, bookmarks, and complex range markers [src/officecli/Handlers/Word/WordHandler.Add.Misc.cs:13-69](). |
| `WordHandler.Set.Element.cs` | Per-element property setters for bookmarks, comments, and Content Controls (SDT) [src/officecli/Handlers/Word/WordHandler.Set.Element.cs:31-120](). |
| `WordBatchEmitter.cs` | Logic for converting a live document into a replayable sequence of CLI commands for `dump --format batch` [src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs:11-48](). |

Sources:
[src/officecli/Handlers/WordHandler.cs:11-12](), [src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-24](), [src/officecli/Handlers/Word/WordHandler.Add.cs:18-54](), [src/officecli/Handlers/Word/WordHandler.Set.cs:70-125](), [src/officecli/Handlers/Word/WordHandler.Helpers.cs:19-79](), [src/officecli/Handlers/Word/WordHandler.Add.Text.cs:13-74](), [src/officecli/Handlers/Word/WordHandler.Add.Table.cs:45-126](), [src/officecli/Handlers/Word/WordHandler.Add.Misc.cs:13-69](), [src/officecli/Handlers/Word/WordHandler.Set.Element.cs:31-120](), [src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs:11-48]()

---

### System Mapping: Natural Language to Code Entities

The diagram below bridges natural language user requests and selectors to the internal `WordHandler` code entities and target OpenXML elements.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserCmd[""add paragraph style=Heading1""]
        UserPath[""/body/p[5]/r[2]""]
        UserQuery[""query p:contains('Summary')""]
    end

    subgraph "Code_Entity_Space"
        WordHandler[""WordHandler.cs""]
        GetAPI[""Get(path)""]
        AddPara[""AddParagraph()""]
        SetAPI[""Set(path, props)""]
        Nav[""NavigateToElement()""]
    end

    subgraph "OpenXML_Space"
        W_P[""w:p (Paragraph)""]
        W_R[""w:r (Run)""]
        W_Styles[""w:styles (StyleDefinitionsPart)""]
    end

    UserCmd --> AddPara
    UserPath --> Nav
    UserQuery --> GetAPI
    AddPara --> W_P
    Nav --> W_R
    GetAPI --> Nav
    SetAPI --> Nav
    W_P --> W_Styles
```

Sources:
[src/officecli/Handlers/Word/WordHandler.Navigation.cs:118-140](), [src/officecli/Handlers/Word/WordHandler.Add.Text.cs:13-74](), [src/officecli/Handlers/Word/WordHandler.Set.cs:70-125](), [src/officecli/Handlers/Word/WordHandler.Add.cs:18-54]()

---

### Navigation and Path Addressing Overview

The handler uses a 1-based XPath-style addressing scheme to locate elements within the OpenXML package structure (`[src/officecli/Handlers/Word/WordHandler.Navigation.cs:118-140]()`).

```mermaid
graph LR
    Path[""/body/p[3]/r[1]""]
    Nav[""WordHandler.Navigation.cs""]
    
    subgraph "OpenXML_Structure"
        Body[""MainDocumentPart.Document.Body""]
        Para[""Paragraph [3]""]
        Run[""Run [1]""]
    end

    Path --> Nav
    Nav --> Body
    Body --> Para
    Para --> Run
```

- **Root Segments**: Supports `/body`, `/styles`, `/header[n]`, `/footer[n]`, `/numbering`, and `/comments` (`[src/officecli/Handlers/Word/WordHandler.Navigation.cs:118-140]()`).
- **Performance Caches**: Utilizes `_lastBodyParagraph` and `_bodyParaCount` caches to prevent $O(n^2)$ penalties during large batch replays (`[src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-24]()`).
- **Style Indexing**: Employs a lazily built `_styleByIdCache` to perform $O(1)$ style-chain resolution per based-on hop (`[src/officecli/Handlers/WordHandler.cs:21-76]()`).

Sources:
[src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-140](), [src/officecli/Handlers/WordHandler.cs:21-76]()

---

### Sub-Topics and Child Pages

#### 1. Reading and Querying Documents
Covering `WordHandler.Navigation.cs` and `Query.cs`, this section details path parsing, body caches, element resolution, and selectors (`[src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-140]()`). It supports multiple view modes (`text`, `annotated`, `outline`, `stats`, `issues`), sections, styles, numbering, footnotes, and document settings.
For details, see [Reading and Querying Documents](#5.1).

#### 2. Modifying Documents: Add and Set
Covering `WordHandler.Add.*`, `Set.*`, and helper methods (`[src/officecli/Handlers/Word/WordHandler.Set.cs:70-125]`, `[src/officecli/Handlers/Word/WordHandler.Add.cs:18-54]()`), this subsystem handles paragraphs, runs, tables, structure, headers/footers, watermarks, content controls (SDT), find-and-replace, tracked revisions, and Twips unit parsing.
For details, see [Modifying Documents: Add and Set](#5.2).

#### 3. Text, Media, Fields, and Form Fields
Managing rich text run formatting, image embedding and sizing via `ImageHelpers` (`[src/officecli/Handlers/Word/WordHandler.ImageHelpers.cs]()`), mutations, Markdown conversion, and field codes (`TOC`, `PAGE`, `SEQ`, `IF`) via `Helpers.Field` and `SeqEval`, this subsystem also controls legacy form fields and internationalization settings.
For details, see [Text, Media, Fields, and Form Fields](#5.3).

#### 4. Word HTML Preview
The Word HTML preview pipeline renders `.docx` files through `ViewAsHtml()` and `ViewAsHtmlCore()`, utilizing `HtmlRenderContext`, the ECMA-376 style cascade (`StyleList.cs`), element renderers, list marker CSS, pagination, and `FontMetricsReader`.
For details, see [Word HTML Preview](#5.4).

#### 5. Word Batch Emitter (dump)
`WordBatchEmitter` and its partials (`Paragraph`, `Table`, `Charts`, `Fields`, `Resources`, `AuxParts`, `Filters`) convert a live document into a replayable batch sequence (`[src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs:11-48]()`), incorporating raw XML canonicalization (`[src/officecli/Handlers/Word/WordBatchEmitter.Resources.cs:71-133]()`) and unsupported-feature warnings.
For details, see [Word Batch Emitter (dump)](#5.5).

Sources:
[src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-140](), [src/officecli/Handlers/Word/WordHandler.Set.cs:70-125](), [src/officecli/Handlers/Word/WordHandler.Add.cs:18-54](), [src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs:11-48](), [src/officecli/Handlers/Word/WordBatchEmitter.Resources.cs:71-133]()

---

