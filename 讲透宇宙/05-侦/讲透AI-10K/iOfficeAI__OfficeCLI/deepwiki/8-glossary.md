<!-- source: DeepWiki mcp.deepwiki.com · repo iOfficeAI/OfficeCLI · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/BatchTypes.cs](src/officecli/BatchTypes.cs)
- [src/officecli/CommandBuilder.Add.cs](src/officecli/CommandBuilder.Add.cs)
- [src/officecli/CommandBuilder.Batch.cs](src/officecli/CommandBuilder.Batch.cs)
- [src/officecli/CommandBuilder.Dump.cs](src/officecli/CommandBuilder.Dump.cs)
- [src/officecli/CommandBuilder.Set.cs](src/officecli/CommandBuilder.Set.cs)
- [src/officecli/CommandBuilder.cs](src/officecli/CommandBuilder.cs)
- [src/officecli/Core/DrawingEffectsHelper.cs](src/officecli/Core/DrawingEffectsHelper.cs)
- [src/officecli/Core/ElementRollback.cs](src/officecli/Core/ElementRollback.cs)
- [src/officecli/Core/EmuConverter.cs](src/officecli/Core/EmuConverter.cs)
- [src/officecli/Core/OutputFormatter.cs](src/officecli/Core/OutputFormatter.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Query.cs](src/officecli/Handlers/Excel/ExcelHandler.Query.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs](src/officecli/Handlers/Excel/ExcelHandler.Remove.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Table.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Table.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.RunFormat.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.RunFormat.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs](src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Table.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Table.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs](src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Misc.cs](src/officecli/Handlers/Word/WordHandler.Add.Misc.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Table.cs](src/officecli/Handlers/Word/WordHandler.Add.Table.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Text.cs](src/officecli/Handlers/Word/WordHandler.Add.Text.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.cs](src/officecli/Handlers/Word/WordHandler.Add.cs)
- [src/officecli/Handlers/Word/WordHandler.Helpers.cs](src/officecli/Handlers/Word/WordHandler.Helpers.cs)
- [src/officecli/Handlers/Word/WordHandler.Navigation.cs](src/officecli/Handlers/Word/WordHandler.Navigation.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.Element.cs](src/officecli/Handlers/Word/WordHandler.Set.Element.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.cs](src/officecli/Handlers/Word/WordHandler.Set.cs)
- [src/officecli/McpServer.cs](src/officecli/McpServer.cs)
- [src/officecli/ResidentServer.cs](src/officecli/ResidentServer.cs)

</details>



This page provides definitions for codebase-specific terminology, domain jargon, and OpenXML concepts utilized within OfficeCLI. It serves as a technical reference for onboarding engineers to understand how natural language requests map to specific internal implementations.

## Core System Terms

### 1. Three-Layer Architecture
OfficeCLI uses a three-layer design pattern to abstract document manipulation from user commands:

- **Semantic Layer:** Handles high-level commands such as `add slide`, `set cell`, or `remove paragraph`. Each Office format handler implements semantic logic through `IDocumentHandler` interfaces. These commands operate on rich, typed abstractions.
- **Query Layer:** Implements path-based addressing similar to XPath, but uses 1-based indices matching user mental models (e.g., `/slide[1]/shape[2]`). It is responsible for locating document elements and resolving selectors with attribute filters. Implementation is found in `*.Query.cs` files.
- **Raw Layer:** Direct manipulation of OpenXML SDK elements for low-level changes. This often involves writing attributes or child elements directly to the OpenXML DOM.

Sources:
[src/officecli/Handlers/Excel/ExcelHandler.Set.cs:19-55](), [src/officecli/Handlers/Word/WordHandler.Set.cs:14-85](), [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:1-50]()

---

### 2. DocumentNode
`DocumentNode` serves as the universal, format-agnostic in-memory representation of any Office document element. It acts as the "common intermediate representation" enabling consistent processing and JSON serialization.

Key fields:
- `Path`: The unique 1-based XPath-like address.
- `Type`: The kind of element (e.g., "slide", "cell", "paragraph").
- `Format`: A key-value map for properties and styles.
- `Children`: Nested nodes representing child elements.

Sources:
[src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:111-118](), [src/officecli/Handlers/Word/WordHandler.Navigation.cs:118-131](), [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:1-50]()

---

### 3. DOM Path (1-based XPath)
OfficeCLI uses a custom XPath-like addressing scheme:
- Indexed paths are 1-based (not zero).
- Paths use element types and occurrences, e.g., `/slide[1]/shape[2]/r[1]`.
- Excel supports familiar notation like `/Sheet1/A1` or whole-column aliases like `B:B`.
- Paths may incorporate attribute filters like `/body/p[size>14pt]`.

Sources:
[src/officecli/Handlers/Excel/ExcelHandler.Set.cs:21-34](), [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:29-59](), [src/officecli/Handlers/Word/WordHandler.Set.cs:53-68]()

---

### 4. Resident Mode
Resident Mode is an optimization where OfficeCLI runs a long-lived background process (`ResidentServer`) that keeps the document loaded in memory to eliminate repeated unzip overhead.

- `ResidentServer.cs` manages the document lifecycle, adaptive autosave, and idle shutdown timers.
- `ResidentClient.cs` provides the IPC interface via named pipes.
- Verbs: `open`, `close`, `save`.

Sources:
[src/officecli/CommandBuilder.cs:27-78](), [src/officecli/CommandBuilder.cs:83-126](), [src/officecli/ResidentServer.cs:14-76]()

---

## Domain & OpenXML Jargon

### EMU (English Metric Unit)
EMU is the fundamental measurement unit in Office drawing schemas.
- 1 inch = 914,400 EMUs.
- 1 cm = 360,000 EMUs.
- `EmuConverter` handles conversions from strings (e.g., "2.5cm", "72pt") to integer EMUs.

Sources:
[src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:40-51](), [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:142-147]()

---

### Toggle Elements
In WordprocessingML, properties like Bold (`<w:b/>`) are "toggle" elements. They are considered "ON" if the element exists and its `w:val` attribute is absent or truthy.
- `IsToggleOn(OpenXmlElement? e)` in `WordHandler.Navigation.cs` handles this logic.

Sources:
[src/officecli/Handlers/Word/WordHandler.Navigation.cs:64-116]()

---

### Twips
A unit of measurement used mainly in Word (Twentieth of a Point).
- 1 point = 20 twips; 1 inch = 1440 twips.
- Used extensively in paragraph and table sizing.

Sources:
[src/officecli/Handlers/Word/WordHandler.Helpers.cs:105-114]()

---

### Orphaned Reference
A relationship ID (`r:id`) in an XML element that points to a non-existent part. This often happens during "dump and replay" operations where a section reference is materialised before its target part. OfficeCLI detects these to prevent "already exists" errors.

Sources:
[src/officecli/Handlers/Word/WordHandler.Add.Misc.cs:110-125]()

---

## Technical Mapping Diagrams

### 1. Semantic Command Dispatch
This diagram maps the flow from a high-level natural language intent to the specific code entities responsible for the modification, bridging natural language space to code entity space.

```mermaid
graph TD
    User[""User/AI Agent: set /slide[1]/shape[1] text='Hello'"""] --> CB[""CommandBuilder.cs: BuildRootCommand""]
    CB --> SafeRun[""CommandBuilder.cs: SafeRun""]
    SafeRun --> DHF[""DocumentHandlerFactory.cs""]
    DHF --> PptxH[""PowerPointHandler.cs""]

    subgraph "PowerPointHandler Mutation Pipeline"
        PptxH --> PptxSet[""PowerPointHandler.Set.cs: SetCore""]
        PptxSet --> PptxShape[""PowerPointHandler.Set.Shape.cs: SetShapeProperties""]
        PptxShape --> SDK[""DocumentFormat.OpenXml SDK""]
    end
```

Sources:
[src/officecli/CommandBuilder.cs:15-35](), [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:1-40](), [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:1-120]()

---

### 2. Excel Path and Unit Resolution
This diagram bridges the "Natural Language Space" of units and sheet addresses to the "Code Entity Space" of parsers and OpenXML wrappers.

```mermaid
graph TD
    Input[""Natural Language: /Sheet1/row[1] height='30pt'"""] --> ExcelSet[""ExcelHandler.Set.cs: SetCore""]
    ExcelSet --> Norm[""ExcelHandler.Set.cs: NormalizeExcelPath""]
    Norm --> FindWS[""ExcelHandler.Set.cs: FindWorksheet""]
    FindWS --> RowH[""ExcelHandler.Helpers.cs: ParseRowHeightPoints""]
    RowH --> EmuC[""EmuConverter.cs: ParseEmu""]
    EmuC --> RowXML[""DocumentFormat.OpenXml.Spreadsheet.Row""]
```

Sources:
[src/officecli/Handlers/Excel/ExcelHandler.Set.cs:36-83](), [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:125-152]()

---

### 3. Word Paragraph Creation and Styling
This diagram illustrates the process of adding a paragraph in Word, including how text and style properties are handled.

```mermaid
graph TD
    NL[""Natural Language: Add paragraph with text 'Hello' and style 'Heading1'"""] --> AddP[""WordHandler.Add.Text.cs: AddParagraph""]
    AddP --> SplitLines[""WordHandler.Add.Text.cs: Line Splitter""]
    AddP --> NewPara[""DocumentFormat.OpenXml.Wordprocessing.Paragraph""]
    AddP --> AssignID[""WordHandler.Add.Text.cs: AssignParaId""]
    AddP --> ResolveStyle[""WordHandler.Add.Text.cs: Style Resolver""]
    ResolveStyle --> StyleIdExists[""WordHandler.Add.Text.cs: StyleIdExists""]
    AddP --> AppendText[""WordHandler.Add.Text.cs: AppendTextWithBreaks""]
    AppendText --> NewRun[""DocumentFormat.OpenXml.Wordprocessing.Run""]
    NewPara --> ParentElement[""OpenXmlElement""]
```

Sources:
[src/officecli/Handlers/Word/WordHandler.Add.Text.cs:13-95](), [src/officecli/Handlers/Word/WordHandler.Add.Text.cs:51]()

---

## Glossary Table

| Term | Context | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **SST** | Excel | Shared String Table: A central table of unique strings referenced by index. | [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:1-50]() |
| **SectPr** | Word | Section Properties: Defines page size, margins, and headers/footers. | [src/officecli/Handlers/Word/WordHandler.Set.cs:1-68]() |
| **Run (r)** | Word/PPTX | A contiguous text block with uniform formatting. | [src/officecli/Handlers/Word/WordHandler.Add.Text.cs:13-50]() |
| **Series (ser)** | Charts | A single data set in a chart (e.g., one bar in a bar chart). | [src/officecli/CommandBuilder.Add.cs:1-50]() |
| **Revision** | Word | A tracked change (insertion, deletion, or property change). | [src/officecli/Handlers/Word/WordHandler.Set.cs:95-125]() |
| **Sparkline** | Excel | A tiny, in-cell chart representation. | [src/officecli/Handlers/Excel/ExcelHandler.Add.cs:150-164]() |
| **NamedRange** | Excel | A human-readable alias for a cell range. | [src/officecli/Handlers/Excel/ExcelHandler.Add.cs:74-76]() |
| **BodyCacheGuard**| Word | A scope that invalidates paragraph caches after mutation. | [src/officecli/Handlers/Word/WordHandler.Navigation.cs:38-45]() |
| **NavCacheClearGuard** | Word | A scope that clears run/row/cell navigation child-index caches on exit, used when a mutation might rewrite a container's child set. | [src/officecli/Handlers/Word/WordHandler.Navigation.cs:57-62]() |
| **NavCacheSafeSetKeys** | Word | A `HashSet` of property keys whose `Set` operation only modifies properties and does not add or remove structural elements. | [src/officecli/Handlers/Word/WordHandler.Set.cs:29-46]() |
| **Compound Line Value** | PowerPoint | A shorthand string format for line properties (color, width, dash style), e.g., "FF0000:1.5:dash". | [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:41-50]() |
| **DrawingRunPropertyAttrs** | PowerPoint | A `HashSet` of attribute names for `CT_TextCharacterProperties` in DrawingML. | [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:58-64]() |
| **ResidentServer** | Core | Long-lived IPC background server keeping documents in memory. | [src/officecli/ResidentServer.cs:14-76]() |

Sources:
[src/officecli/Handlers/Word/WordHandler.Navigation.cs](), [src/officecli/Handlers/Excel/ExcelHandler.Set.cs](), [src/officecli/Handlers/Word/WordHandler.Set.cs](), [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs](), [src/officecli/ResidentServer.cs]()