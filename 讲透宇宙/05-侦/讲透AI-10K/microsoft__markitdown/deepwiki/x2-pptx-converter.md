<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/markitdown · extra page PPTX Converter · fetched 2026-11-19 -->

# PPTX Converter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/converters/_pptx_converter.py](packages/markitdown/src/markitdown/converters/_pptx_converter.py)
- [packages/markitdown/tests/test_files/test.pptx](packages/markitdown/tests/test_files/test.pptx)

</details>



## Purpose and Scope

This document describes the `PptxConverter` class, which converts Microsoft PowerPoint (PPTX) files to Markdown format. The converter processes slides sequentially, extracting text content, tables, charts, images with optional LLM-based captions, and speaker notes. The converter preserves document structure by converting slide titles to Markdown headers, tables to Markdown table syntax, and charts to tabular representations.

For information about the parent Office Document Converters overview, see [Office Document Converters](). For details on LLM integration for image captioning used by this converter, see [LLM Integration for Image Captioning](). For the base converter interface, see [DocumentConverter Interface]().

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:34-41]()

---

## Dependencies and File Acceptance

The `PptxConverter` requires the `python-pptx` library as an optional dependency. Users must install it via the `[pptx]` feature group.

The converter accepts files based on extension and MIME type matching:

| Criterion | Accepted Values |
|-----------|----------------|
| File Extension | `.pptx` |
| MIME Type Prefix | `application/vnd.openxmlformats-officedocument.presentationml` |

If the `python-pptx` dependency is missing, the converter raises a `MissingDependencyException` with installation instructions when attempting conversion.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:17-32](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:43-59](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:68-79]()

---

## Conversion Pipeline

```mermaid
flowchart TD
    Start["convert(file_stream, stream_info)"] --> CheckDeps{"python-pptx<br/>available?"}
    CheckDeps -->|No| RaiseDep["Raise MissingDependencyException"]
    CheckDeps -->|Yes| LoadPres["pptx.Presentation(file_stream)"]
    
    LoadPres --> InitVars["Initialize:<br/>md_content = ''<br/>slide_num = 0"]
    
    InitVars --> LoopSlides{"For each slide<br/>in presentation.slides"}
    
    LoopSlides --> IncrSlide["slide_num += 1"]
    IncrSlide --> AddComment["Add comment:<br/>'Slide number: {slide_num}'"]
    
    AddComment --> GetTitle["Get slide.shapes.title"]
    
    GetTitle --> SortShapes["Sort shapes by<br/>(top, left) position"]
    
    SortShapes --> LoopShapes{"For each shape<br/>in sorted_shapes"}
    
    LoopShapes --> CheckType["get_shape_content(shape)"]
    
    CheckType --> IsPicture{"_is_picture(shape)?"}
    IsPicture -->|Yes| ProcessImage["Process image:<br/>- LLM caption (if configured)<br/>- Alt text from element<br/>- Base64 or placeholder"]
    
    IsPicture -->|No| IsTable{"_is_table(shape)?"}
    IsTable -->|Yes| ProcessTable["_convert_table_to_markdown()"]
    
    IsTable -->|No| HasChart{"shape.has_chart?"}
    HasChart -->|Yes| ProcessChart["_convert_chart_to_markdown()"]
    
    HasChart -->|No| HasText{"shape.has_text_frame?"}
    HasText -->|Yes| CheckTitle{"shape == title?"}
    CheckTitle -->|Yes| AddHeader["Add: '# ' + shape.text"]
    CheckTitle -->|No| AddText["Add: shape.text"]
    
    HasText -->|No| IsGroup{"shape.shape_type<br/>== GROUP?"}
    IsGroup -->|Yes| RecurseGroup["Recursively process<br/>sorted subshapes"]
    
    IsGroup -->|No| NextShape
    
    ProcessImage --> NextShape["Next shape"]
    ProcessTable --> NextShape
    ProcessChart --> NextShape
    AddHeader --> NextShape
    AddText --> NextShape
    RecurseGroup --> NextShape
    
    NextShape --> LoopShapes
    
    LoopShapes -->|Done| CheckNotes{"slide.has_notes_slide?"}
    CheckNotes -->|Yes| AddNotes["Add notes section:<br/>'### Notes:'<br/>+ notes_text_frame.text"]
    CheckNotes -->|No| NextSlide
    AddNotes --> NextSlide["Next slide"]
    
    NextSlide --> LoopSlides
    
    LoopSlides -->|Done| Return["Return DocumentConverterResult<br/>(markdown=md_content.strip())"]
    
    RaiseDep --> End["End"]
    Return --> End
```

**Conversion Pipeline Flow**

The diagram above illustrates the complete conversion process implemented in the `convert()` method. The process iterates through slides sequentially, sorting shapes by position (top-to-bottom, left-to-right) to preserve reading order, and dispatches each shape to specialized processing based on its type.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:61-200]()

---

## Shape Type Handling

### Pictures and Images

```mermaid
graph TB
    CheckPic["_is_picture(shape)"] --> CheckType{"shape.shape_type"}
    CheckType -->|"MSO_SHAPE_TYPE.PICTURE"| ReturnTrue1["Return True"]
    CheckType -->|"MSO_SHAPE_TYPE.PLACEHOLDER"| HasImage{"hasattr(shape, 'image')?"}
    HasImage -->|Yes| ReturnTrue2["Return True"]
    HasImage -->|No| ReturnFalse["Return False"]
    CheckType -->|Other| ReturnFalse
    
    subgraph "Image Processing (if _is_picture returns True)"
        GetBlob["shape.image.blob"] --> PrepareStream["Create io.BytesIO(blob)"]
        PrepareStream --> CheckLLM{"llm_client and<br/>llm_model<br/>provided?"}
        
        CheckLLM -->|Yes| CreateStreamInfo["StreamInfo(<br/>mimetype=shape.image.content_type,<br/>extension=from filename,<br/>filename=shape.image.filename)"]
        CreateStreamInfo --> CallCaption["llm_caption(<br/>image_stream,<br/>stream_info,<br/>client, model, prompt)"]
        CallCaption --> GetLLMDesc["llm_description"]
        
        CheckLLM -->|No| SkipLLM["llm_description = ''"]
        
        GetLLMDesc --> GetAlt["Get alt_text from<br/>shape._element._nvXxPr.cNvPr.attrib"]
        SkipLLM --> GetAlt
        
        GetAlt --> CombineAlt["Combine llm_description<br/>and alt_text"]
        CombineAlt --> CleanAlt["Clean: remove [\\r\\n\\[\\]]<br/>normalize whitespace"]
        
        CleanAlt --> CheckDataURI{"keep_data_uris<br/>option?"}
        CheckDataURI -->|True| Base64["base64.b64encode(blob)<br/>Output: data URI format"]
        CheckDataURI -->|False| Placeholder["Generate filename<br/>from shape.name<br/>Output: placeholder link"]
    end
```

**Image Handling Architecture**

The converter identifies pictures through two criteria: direct picture shapes (`MSO_SHAPE_TYPE.PICTURE`) or placeholder shapes containing images. Image processing includes optional LLM-based captioning via `llm_caption()`, alt text extraction from embedded metadata, and output formatting as either base64 data URIs or placeholder links.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:92-152](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:202-208](), [packages/markitdown/src/markitdown/converters/_llm_caption.py:7-50]()

### Tables

The converter transforms PowerPoint tables to Markdown tables using an HTML intermediary:

```mermaid
graph LR
    TableShape["shape.table"] --> BuildHTML["Build HTML table<br/>(first row as &lt;th&gt;)"]
    BuildHTML --> HTMLString["&lt;html&gt;&lt;body&gt;&lt;table&gt;...&lt;/table&gt;&lt;/body&gt;&lt;/html&gt;"]
    HTMLString --> HtmlConverter["HtmlConverter.convert_string()"]
    HtmlConverter --> MDTable["Markdown table output"]
```

**Table Conversion Process**

The `_convert_table_to_markdown()` method constructs an HTML table string, marking the first row as headers (`<th>` tags) and subsequent rows as data cells (`<td>` tags). The HTML string is then passed to `HtmlConverter.convert_string()` to produce Markdown table syntax.

| Implementation Detail | Code Location |
|----------------------|---------------|
| HTML table construction | [packages/markitdown/src/markitdown/converters/_pptx_converter.py:215-228]() |
| HTML-to-Markdown conversion | [packages/markitdown/src/markitdown/converters/_pptx_converter.py:230-233]() |
| HtmlConverter initialization | [packages/markitdown/src/markitdown/converters/_pptx_converter.py:39-41]() |

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:155-156](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:210-213](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:215-233]()

### Charts

Charts are converted to Markdown tables representing their data. The `_convert_chart_to_markdown()` method extracts:
- Chart title from `chart.chart_title.text_frame.text` (if `chart.has_title`)
- Category names from `chart.plots[0].categories`
- Series names and values from `chart.series`

Unsupported chart types (detected via `ValueError` with message "unsupported plot type") or exceptions during processing result in the placeholder text `[unsupported chart]`.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:159-160](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:235-264]()

### Text Frames

Text frames are processed based on their role:

| Shape Type | Markdown Output | Code Logic |
|-----------|----------------|------------|
| Title shape | `# {text}` | `shape == title` → prepend `"# "` |
| Other text frames | Plain text | Direct `shape.text` output |

Text content is stripped of leading whitespace for titles to ensure proper Markdown header formatting.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:163-167]()

### Group Shapes

Group shapes (`MSO_SHAPE_TYPE.GROUP`) contain nested shapes that require recursive processing. The nested `get_shape_content()` function handles group shapes by recursively processing their subshapes in position-sorted order, ensuring consistent visual-to-textual mapping.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:170-179]()

---

## Shape Sorting and Position Ordering

All shapes on each slide are sorted by position to preserve reading order. The sort key uses `(top, left)` coordinates, treating shapes without position attributes as appearing first (`float("-inf")`). This produces top-to-bottom, left-to-right traversal order.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:181-187]()

---

## Notes Slide Processing

If a slide contains speaker notes (`slide.has_notes_slide`), the converter appends a notes section. The notes text is extracted from `slide.notes_slide.notes_text_frame.text` and appended after all shape content processing completes.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:193-198]()

---

## Configuration Options

The `PptxConverter` accepts keyword arguments passed through the `**kwargs` parameter:

| Option | Type | Purpose | Default | Used In |
|--------|------|---------|---------|---------|
| `llm_client` | LLM client object | Client for image captioning | `None` | Image processing |
| `llm_model` | str | Model identifier for captioning | `None` | Image processing |
| `llm_prompt` | str | Custom prompt for captioning | `None` | Image processing |
| `keep_data_uris` | bool | Embed images as base64 data URIs | `False` | Image output format |

These options are forwarded from the `MarkItDown` class initialization parameters and enable optional LLM-based image description generation.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:102-126](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:144-152]()

---

## Class Structure and Dependencies

```mermaid
classDiagram
    class DocumentConverter {
        <<abstract>>
        +accepts(file_stream, stream_info, **kwargs) bool
        +convert(file_stream, stream_info, **kwargs) DocumentConverterResult
    }
    
    class PptxConverter {
        -_html_converter: HtmlConverter
        +__init__()
        +accepts(file_stream, stream_info, **kwargs) bool
        +convert(file_stream, stream_info, **kwargs) DocumentConverterResult
        -_is_picture(shape) bool
        -_is_table(shape) bool
        -_convert_table_to_markdown(table, **kwargs) str
        -_convert_chart_to_markdown(chart) str
    }
    
    class HtmlConverter {
        +convert_string(html_string, **kwargs) DocumentConverterResult
    }
    
    class StreamInfo {
        +mimetype: str | None
        +extension: str | None
        +filename: str | None
    }
    
    class DocumentConverterResult {
        +markdown: str
        +text_content: str
    }
    
    DocumentConverter <|-- PptxConverter
    PptxConverter --> HtmlConverter: uses for table conversion
    PptxConverter ..> StreamInfo: accepts
    PptxConverter ..> DocumentConverterResult: returns
    PptxConverter ..> "python-pptx": depends on
    PptxConverter ..> llm_caption: calls for image descriptions
```

**PptxConverter Class Architecture**

The `PptxConverter` extends the abstract `DocumentConverter` interface, implementing file acceptance logic and conversion logic. It maintains an `HtmlConverter` instance for table conversion and depends on the external `python-pptx` library. The converter integrates with the LLM captioning system through the `llm_caption` function.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:1-16](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:34-41](), [packages/markitdown/src/markitdown/_base_converter.py:42-106]()

---

## Output Format

The converter produces a single Markdown string where each slide is preceded by an HTML comment indicating its number. Slide titles become level-1 Markdown headers. The output is stripped of leading/trailing whitespace before being wrapped in a `DocumentConverterResult` object.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:88](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:200]()

---

