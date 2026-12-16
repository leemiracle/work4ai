<!-- source: DeepWiki mcp.deepwiki.com · repo presenton/presenton · page 8 Export & Conversion · fetched 2026-11-19 -->

# Export & Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)

</details>



This page documents the presentation export and format conversion system in Presenton. It covers the complete pipeline for converting rendered slide presentations from their in-browser representation to downloadable files in PPTX and PDF formats.

**Scope:** This page focuses on the export workflow, DOM scraping, data model conversion, and file generation. For information about the initial presentation generation and content creation, see [Presentation Generation](#5). For details about slide rendering in the editor, see [Slide Rendering](#6.6).

---

## Overview

Presenton's export system transforms React-rendered presentations into standard office formats through a multi-stage pipeline:

1.  **Save-before-export**: Presentation data is persisted to the database via the frontend state.
2.  **DOM scraping**: Puppeteer extracts visual attributes from rendered HTML in a headless browser.
3.  **Model conversion**: HTML element attributes are converted to structured PPTX data models.
4.  **File generation**: Python (`python-pptx`) or Node.js (Puppeteer PDF) creates the final file.
5.  **Download delivery**: The file path is returned for user download.

The system maintains type safety across the TypeScript/Python boundary through mirrored data models and supports complex visual properties including shadows, borders, image clipping, and rich text formatting.

**Sources:** [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:32-68](), [servers/fastapi/services/pptx_presentation_creator.py:55-65]()

---

## Export Architecture

The export architecture follows a save-before-export pattern to ensure data consistency. Both export formats share the initial save step but diverge in their rendering approach: PPTX uses DOM scraping and model conversion, while PDF uses direct Puppeteer rendering.

### System Workflow Diagram

```mermaid
flowchart TB
    User["User clicks Export button"]
    
    subgraph "Frontend (Next.js)"
        Header["Header Component<br/>handleExportPptx / handleExportPdf"]
        SaveData["PresentationGenerationApi<br/>updatePresentationContent()"]
        GetModel["GET /api/presentation_to_pptx_model"]
        ExportPDF["POST /api/export-as-pdf"]
    end
    
    subgraph "Puppeteer Scraping (Node.js)"
        PuppeteerLaunch["puppeteer.launch()"]
        PageLoad["page.goto('/pdf-maker?id=...')"]
        ScrapeAttrs["getSlidesAttributes()"]
        Screenshot["screenshotElement()"]
    end
    
    subgraph "Model Conversion"
        ConvertFunc["convertElementAttributesToPptxSlides()"]
        ElementToPptx["convertElementToPptxShape()"]
        PptxModel["PptxPresentationModel (JSON)"]
    end
    
    subgraph "Backend Export (FastAPI)"
        PPTXEndpoint["POST /api/v1/ppt/presentation/export/pptx"]
        PptxCreator["PptxPresentationCreator"]
        PythonPptx["python-pptx library"]
        PDFEndpoint["Puppeteer PDF generation"]
    end
    
    subgraph "File Storage"
        AppData["APP_DATA_DIRECTORY/exports/"]
        Download["File download to user"]
    end
    
    User --> Header
    Header --> SaveData
    SaveData --> GetModel
    SaveData --> ExportPDF
    
    GetModel --> PuppeteerLaunch
    PuppeteerLaunch --> PageLoad
    PageLoad --> ScrapeAttrs
    ScrapeAttrs --> Screenshot
    Screenshot --> ConvertFunc
    
    ConvertFunc --> ElementToPptx
    ElementToPptx --> PptxModel
    
    PptxModel --> PPTXEndpoint
    PPTXEndpoint --> PptxCreator
    PptxCreator --> PythonPptx
    PythonPptx --> AppData
    
    ExportPDF --> PDFEndpoint
    PDFEndpoint --> AppData
    
    AppData --> Download
```

**Sources:** [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:32-56](), [servers/nextjs/app/api/export-as-pdf/route.ts:8-103]()

---

## PPTX Export Pipeline

For details, see [PPTX Export](#8.2).

### DOM Scraping & Attribute Extraction
The PPTX export begins by launching a headless Chromium instance via Puppeteer. The route handler `GET /api/presentation_to_pptx_model` navigates to a specialized rendering page (`/pdf-maker`) and extracts computed styles for every slide element.

- **Viewport**: Fixed at 1280x720 to match standard 16:9 presentation dimensions [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:98-98]().
- **Post-Processing**: Elements like SVGs are converted to PNGs using the `sharp` library to ensure compatibility with PowerPoint [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:216-234]().
- **Recursive Extraction**: The system traverses the DOM to capture `font`, `position`, `background`, and `shadow` attributes [servers/nextjs/types/element_attibutes.ts:3-76]().

### Model Conversion
The `convertElementAttributesToPptxSlides` function transforms the raw DOM attributes into a structured `PptxPresentationModel`.

- **Shape Mapping**: Logic in `convertElementToPptxShape` determines if an element should be a `PptxTextBoxModel`, `PptxAutoShapeBoxModel`, or `PptxPictureBoxModel` based on tags and CSS classes [servers/nextjs/utils/pptx_models_utils.ts:79-104]().
- **Coordinate Normalization**: All positions are rounded and converted to relative offsets from the slide root [servers/nextjs/utils/pptx_models_utils.ts:107-112]().

**Sources:** [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:32-68](), [servers/nextjs/utils/pptx_models_utils.ts:55-77]()

---

## PDF Export Pipeline

For details, see [PDF Export](#8.3).

PDF export is handled by a dedicated Next.js API route `POST /api/export-as-pdf`. Unlike PPTX, it does not decompose the presentation into a data model but prints the rendered DOM directly.

- **Wait Logic**: The route uses `page.waitForFunction` to ensure that at least 99% of visual elements are fully loaded and visible before printing [servers/nextjs/app/api/export-as-pdf/route.ts:45-67]().
- **Puppeteer Print**: It utilizes `page.pdf()` with `printBackground: true` and 0 margins to capture the full slide layout [servers/nextjs/app/api/export-as-pdf/route.ts:74-79]().
- **Storage**: Files are saved to the `exports` subdirectory within the path defined by `APP_DATA_DIRECTORY` [servers/nextjs/app/api/export-as-pdf/route.ts:91-95]().

**Sources:** [servers/nextjs/app/api/export-as-pdf/route.ts:8-103]()

---

## PPTX Data Models

For details, see [PPTX Data Models](#8.4).

The system uses a strict hierarchy of models to describe presentation content. These are mirrored between TypeScript (`types/pptx_models.ts`) and Python (`models/pptx_models.py`).

| Model Class | Purpose |
| :--- | :--- |
| `PptxPresentationModel` | Root container for all slides [servers/fastapi/models/pptx_models.py:168-172](). |
| `PptxSlideModel` | Contains slide-level background and a list of shapes [servers/fastapi/models/pptx_models.py:157-166](). |
| `PptxTextBoxModel` | Represents text containers with wrapping and alignment [servers/fastapi/models/pptx_models.py:113-120](). |
| `PptxAutoShapeBoxModel` | Represents rectangles, circles, and rounded boxes [servers/fastapi/models/pptx_models.py:122-133](). |
| `PptxPictureBoxModel` | Represents images with clipping and fit settings [servers/fastapi/models/pptx_models.py:135-146](). |

**Sources:** [servers/nextjs/types/pptx_models.ts:283-325](), [servers/fastapi/models/pptx_models.py:10-172]()

---

## Image Processing

For details, see [Image Processing](#8.5).

The Python backend performs advanced image manipulation using the `Pillow` (PIL) library before inserting them into the PPTX file. This ensures that CSS properties like `object-fit: cover` are accurately reflected in the final document.

- **Fitting & Clipping**: `fit_image` and `clip_image` handle aspect ratio adjustments [servers/fastapi/utils/image_utils.py:8-46]().
- **Visual Effects**: `round_image_corners` applies masks for rounded borders, and `set_image_opacity` modifies the alpha channel [servers/fastapi/utils/image_utils.py:49-116](), [servers/fastapi/utils/image_utils.py:175-194]().
- **Inversion**: `invert_image` is used for specific filters [servers/fastapi/utils/image_utils.py:119-138]().

**Sources:** [servers/fastapi/services/pptx_presentation_creator.py:42-49](), [servers/fastapi/utils/image_utils.py:1-259]()

---

## Element Attribute Extraction

For details, see [Element Attribute Extraction](#8.6).

The extraction logic in `servers/nextjs/app/api/presentation_to_pptx_model/route.ts` bridges the gap between the browser's rendered state and the structured data models.

### Attribute Mapping

```mermaid
graph LR
    subgraph "Browser DOM (HTML/CSS)"
        CSS_BG["backgroundColor"]
        CSS_FONT["fontFamily / fontSize"]
        CSS_RECT["getBoundingClientRect()"]
        CSS_RAD["borderRadius"]
    end

    subgraph "PPTX Model Entities"
        M_FILL["PptxFillModel"]
        M_FONT["PptxFontModel"]
        M_POS["PptxPositionModel"]
        M_SHAPE["PptxAutoShapeBoxModel"]
    end

    CSS_BG --> M_FILL
    CSS_FONT --> M_FONT
    CSS_RECT --> M_POS
    CSS_RAD --> M_SHAPE
```

- **Rich Text**: `InlineHTMLToRunsParser` parses inline HTML (like `<strong>` or `<em>`) into `PptxTextRunModel` objects to preserve formatting within PowerPoint text frames [servers/fastapi/services/html_to_text_runs_service.py:7-33]().
- **Compatibility**: The `PptxPresentationCreator` includes a `fix_keynote_compatibility` method that patches the resulting XML to ensure files open correctly in stricter parsers like Apple Keynote [servers/fastapi/services/pptx_presentation_creator.py:74-160]().

**Sources:** [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:128-145](), [servers/fastapi/services/pptx_presentation_creator.py:74-160](), [servers/fastapi/services/html_to_text_runs_service.py:7-33]()

---

