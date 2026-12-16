<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/chandra · page 6 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/input.py](chandra/input.py)
- [chandra/output.py](chandra/output.py)
- [chandra/prompts.py](chandra/prompts.py)
- [chandra/scripts/vllm.py](chandra/scripts/vllm.py)

</details>



This document covers the three essential processing components that handle data transformation in Chandra: **Input Processing**, **Output Processing**, and **Prompts System**. These components form the boundaries of the inference pipeline, preparing data for model inference and transforming model outputs into usable formats.

For information about the inference system itself (InferenceManager and backends), see [Inference System](#5). For details about data schemas used between these components, see [Data Schemas](#4.3).

## Overview

The core components work together to transform raw files into structured OCR outputs:

```mermaid
graph LR
    Input["Input Processing<br/>chandra.input"]
    Prompts["Prompts System<br/>chandra.prompts"]
    Inference["Inference Pipeline<br/>(see section 5)"]
    Output["Output Processing<br/>chandra.output"]
    
    Files["PDF/Image Files"] --> Input
    Input --> Images["PIL.Image objects"]
    Images --> Inference
    Prompts -.provides templates.-> Inference
    Inference --> RawHTML["Raw HTML<br/>with annotations"]
    RawHTML --> Output
    Images --> Output
    Output --> Formats["Markdown<br/>HTML<br/>JSON<br/>Images"]
```

**Sources:** [chandra/input.py:1-77](), [chandra/output.py:1-229](), [chandra/prompts.py:1-108]()

## Component Interaction

The three components are loosely coupled through well-defined interfaces:

| Component | Input | Output | Primary Responsibility |
|-----------|-------|--------|----------------------|
| **Input Processing** | File paths, configuration | `List[PIL.Image]` | Load and preprocess documents |
| **Prompts System** | Prompt type string | Template string | Define OCR instructions |
| **Output Processing** | Raw HTML, PIL Image | Markdown, HTML, JSON, Image dict | Parse and format results |

```mermaid
flowchart TB
    subgraph InputModule["chandra.input module"]
        LoadFile["load_file()<br/>Entry point"]
        LoadPDF["load_pdf_images()<br/>PDF → Images"]
        LoadImage["load_image()<br/>Image → PIL.Image"]
        ParseRange["parse_range_str()<br/>Parse page ranges"]
        Flatten["flatten()<br/>Flatten PDF annotations"]
    end
    
    subgraph PromptsModule["chandra.prompts module"]
        PromptMapping["PROMPT_MAPPING dict<br/>'ocr_layout': template<br/>'ocr': template"]
        AllowedTags["ALLOWED_TAGS list<br/>37 HTML tags"]
        AllowedAttrs["ALLOWED_ATTRIBUTES list<br/>13 attributes"]
        LayoutPrompt["OCR_LAYOUT_PROMPT str<br/>Instructions + labels"]
        OCRPrompt["OCR_PROMPT str<br/>Simple OCR instructions"]
    end
    
    subgraph OutputModule["chandra.output module"]
        ParseLayout["parse_layout()<br/>HTML → LayoutBlock list"]
        ParseHTML["parse_html()<br/>Filter and modify HTML"]
        ParseMD["parse_markdown()<br/>HTML → Markdown"]
        ExtractImages["extract_images()<br/>Crop image regions"]
        LayoutBlock["LayoutBlock dataclass<br/>bbox, label, content"]
        Markdownify["Markdownify class<br/>Custom converter"]
    end
    
    LoadFile --> LoadPDF
    LoadFile --> LoadImage
    LoadPDF --> ParseRange
    LoadPDF --> Flatten
    
    PromptMapping --> LayoutPrompt
    PromptMapping --> OCRPrompt
    LayoutPrompt --> AllowedTags
    LayoutPrompt --> AllowedAttrs
    
    ParseLayout --> LayoutBlock
    ParseMD --> Markdownify
```

**Sources:** [chandra/input.py:1-77](), [chandra/output.py:1-229](), [chandra/prompts.py:1-108]()

## Input Processing Module

The `chandra.input` module handles loading and preprocessing of PDF and image files. It provides a unified interface through `load_file()` that dispatches to appropriate handlers based on file type.

### Core Functions

```mermaid
graph TB
    LoadFile["load_file(filepath, config)<br/>Main entry point"]
    ParseRange["parse_range_str(range_str)<br/>Returns List[int]"]
    LoadPDF["load_pdf_images(filepath, page_range,<br/>image_dpi, min_pdf_image_dim)<br/>Returns List[Image.Image]"]
    LoadImage["load_image(filepath, min_image_dim)<br/>Returns Image.Image"]
    Flatten["flatten(page, flag)<br/>Flattens PDF annotations"]
    
    LoadFile --> ParseRange
    LoadFile --> LoadPDF
    LoadFile --> LoadImage
    LoadPDF --> Flatten
```

**Key Functions:**

| Function | Parameters | Returns | Purpose |
|----------|------------|---------|---------|
| `load_file()` | `filepath: str, config: dict` | `List[Image.Image]` | Auto-detect file type and load [chandra/input.py:66-76]() |
| `load_pdf_images()` | `filepath, page_range, image_dpi, min_pdf_image_dim` | `List[Image.Image]` | Extract PDF pages as images [chandra/input.py:27-50]() |
| `load_image()` | `filepath, min_image_dim` | `Image.Image` | Load and scale image [chandra/input.py:16-24]() |
| `parse_range_str()` | `range_str: str` | `List[int]` | Parse "1,3-5,7" to [1,3,4,5,7] [chandra/input.py:53-63]() |
| `flatten()` | `page, flag` | `None` | Flatten PDF form fields [chandra/input.py:10-14]() |

**Sources:** [chandra/input.py:10-77]()

### PDF Processing Details

The PDF loading pipeline uses `pypdfium2` for rendering and includes several preprocessing steps:

1. **Page Range Parsing** - [chandra/input.py:53-63]() converts range strings like `"1-5,10,15-20"` into integer lists.
2. **DPI Calculation** - [chandra/input.py:40-42]() computes appropriate DPI based on minimum page dimension to ensure minimum output size.
3. **Annotation Flattening** - [chandra/input.py:10-14]() converts form fields and annotations to static content using `pdfium_c.FPDFPage_Flatten`.
4. **RGB Conversion** - [chandra/input.py:46]() ensures consistent color space.

**Sources:** [chandra/input.py:27-50]()

### Image Scaling

Images are automatically scaled to meet minimum dimension requirements:

- **Regular images:** Minimum dimension of `settings.MIN_IMAGE_DIM` (default: 28 pixels) - [chandra/input.py:20-23]().
- **PDF pages:** Minimum dimension of `settings.MIN_PDF_IMAGE_DIM` (default: 2048 pixels) - [chandra/input.py:40-42]().

The scaling maintains aspect ratio using `Image.Resampling.LANCZOS` for high-quality results.

**Sources:** [chandra/input.py:16-24]()

## Output Processing Module

The `chandra.output` module transforms raw HTML from the inference model into multiple output formats. It handles layout extraction, hallucination cleanup, and Markdown conversion.

### Processing Pipeline

```mermaid
flowchart TB
    RawHTML["Raw HTML from model<br/>Contains data-bbox and<br/>data-label attributes"]
    SourceImage["Source PIL.Image<br/>Original document"]
    
    subgraph ParseLayout["parse_layout(html, image, bbox_scale)"]
        ExtractDivs["Extract top-level divs"]
        ParseBBox["Parse data-bbox attributes"]
        ScaleBBox["Scale to image dimensions"]
        CreateBlocks["Create LayoutBlock objects"]
    end
    
    subgraph ParseHTML["parse_html(html, include_headers_footers,<br/>include_images)"]
        FilterDivs["Filter headers/footers"]
        UpdateImgSrc["Update img src attributes"]
        WrapText["Wrap text in p tags"]
        Cleanup["Strip img without src"]
    end
    
    subgraph ParseMD["parse_markdown(html, include_headers_footers,<br/>include_images)"]
        CallParseHTML["Call parse_html()"]
        InitMarkdownify["Initialize Markdownify"]
        ConvertMath["Convert math delimiters"]
        ConvertTable["Preserve tables"]
    end
    
    RawHTML --> ParseLayout
    SourceImage --> ParseLayout
    ParseLayout --> LayoutBlocks["List[LayoutBlock]"]
    
    RawHTML --> ParseHTML
    ParseHTML --> CleanHTML["Cleaned HTML string"]
    
    RawHTML --> ParseMD
    ParseMD --> Markdown["Markdown string"]
```

**Sources:** [chandra/output.py:24-229]()

### Layout Block Extraction

The `parse_layout()` function extracts structural information from annotated HTML:

```mermaid
graph LR
    HTML["HTML with<br/>data-bbox='x0 y0 x1 y1'<br/>data-label='Text'"]
    Parse["parse_layout()"]
    Block1["LayoutBlock<br/>bbox: [10,20,100,50]<br/>label: 'Text'<br/>content: 'p>Hello</p>'"]
    
    HTML --> Parse
    Parse --> Block1
```

**Processing Steps:**
1. Extract top-level `<div>` elements [chandra/output.py:201]().
2. Parse `data-bbox` attribute (space-separated integers) [chandra/output.py:211-216]().
3. Scale bounding boxes from model space to image dimensions [chandra/output.py:203-204, 222-227]().
4. Create `LayoutBlock` dataclass instances [chandra/output.py:229]().

The `LayoutBlock` dataclass is defined at [chandra/output.py:192-196]():
```python
@dataclass
class LayoutBlock:
    bbox: list[int]
    label: str
    content: str
```

**Sources:** [chandra/output.py:192-229]()

### HTML Filtering and Modification

The `parse_html()` function performs several transformations:

| Transformation | Implementation | Purpose |
|----------------|----------------|---------|
| **Header/Footer Filtering** | [chandra/output.py:59-62]() | Remove page headers/footers when `include_headers_footers=False` |
| **Image Filtering** | [chandra/output.py:63-65]() | Remove images when `include_images=False` |
| **Image Source Update** | [chandra/output.py:67-77]() | Replace img src with generated filenames [chandra/output.py:19-21]() |
| **Hallucination Cleanup** | [chandra/output.py:79-83]() | Strip `<img>` tags without `src` in non-image blocks |
| **Text Wrapping** | [chandra/output.py:85-93]() | Wrap bare text in `<p>` tags |

**Sources:** [chandra/output.py:44-97]()

### Markdown Conversion

The `Markdownify` class [chandra/output.py:100-164]() extends the base `MarkdownConverter` with custom handlers for mathematical expressions and tables.

**Math Delimiter Handling:**
- **Inline math:** `<math>` → `$ ... $` [chandra/output.py:121-128]().
- **Block math:** `<math display="block">` → `$$ ... $$` [chandra/output.py:112-120]().

**Table Preservation:**
Tables are kept as raw HTML rather than converted to Markdown tables [chandra/output.py:130-131](). This preserves complex table structures.

**Sources:** [chandra/output.py:100-189]()

## Prompts System Module

The `chandra.prompts` module defines the instructions and constraints for OCR inference.

### Allowed Elements

**Tag List:** [chandra/prompts.py:1-38]() defines 37 allowed HTML tags including `math`, `table`, `chem`, and `mermaid` (via `img` alt).

**Attribute List:** [chandra/prompts.py:39-54]() defines 15 allowed attributes including `data-bbox` and `data-label`.

**Sources:** [chandra/prompts.py:1-54]()

### Prompt Templates

The module provides two prompt types through `PROMPT_MAPPING` [chandra/prompts.py:105-108]():

1.  **OCR Layout Prompt (`ocr_layout`):** Instructs the model to produce HTML with `data-bbox` and `data-label` annotations using 20 specific labels [chandra/prompts.py:72-97]().
2.  **Simple OCR Prompt (`ocr`):** Instructs the model to produce standard HTML without layout metadata [chandra/prompts.py:99-103]().

### Formatting Guidelines

The `PROMPT_ENDING` [chandra/prompts.py:56-70]() provides detailed instructions:
- **Math:** Use `<math>` tags with KaTeX-compatible LaTeX.
- **Images:** Describe images in the `alt` attribute of `<img>`. Convert charts to high-fidelity data and diagrams to Mermaid.
- **Chemistry:** Use `<chem>` tags for formulas with SMILES.

**Sources:** [chandra/prompts.py:56-108]()

## Child Pages

For detailed technical specifications of these components, see:
- [Input Processing](#6.1)
- [Output Processing](#6.2)
- [Prompts System](#6.3)

---

