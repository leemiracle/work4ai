<!-- source: DeepWiki mcp.deepwiki.com · repo run-llama/liteparse · page 5 OCR Subsystem · fetched 2026-11-19 -->

# OCR Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/src/main.rs](crates/liteparse/src/main.rs)
- [crates/liteparse/src/ocr/http_simple.rs](crates/liteparse/src/ocr/http_simple.rs)
- [crates/liteparse/src/ocr/mod.rs](crates/liteparse/src/ocr/mod.rs)
- [crates/liteparse/src/ocr/tesseract.rs](crates/liteparse/src/ocr/tesseract.rs)
- [crates/liteparse/src/ocr_merge.rs](crates/liteparse/src/ocr_merge.rs)
- [demo/docs/long_tiny_text.pdf](demo/docs/long_tiny_text.pdf)

</details>



The OCR (Optical Recognition) subsystem in LiteParse is a pluggable architecture designed for both local processing and high-performance external processing. It extracts text from images, scanned PDF pages, or specific regions where native PDF text extraction is insufficient or garbled.

## Pluggable OCR Architecture

The subsystem is built around the `OcrEngine` trait [crates/liteparse/src/ocr/mod.rs:40-60](), which abstracts implementation details from the core parsing logic. This allows the `LiteParse` orchestrator to interact with different engines through a unified interface.

### The OcrEngine Trait
Any OCR implementation must implement:
*   **`name()`**: Returns a string identifier for the engine [crates/liteparse/src/ocr/mod.rs:41-41]().
*   **`prefers_grayscale()`**: Indicates if the engine wants 1-channel grayscale (e.g., Tesseract) or 3-channel RGB [crates/liteparse/src/ocr/mod.rs:44-46]().
*   **`recognize()`**: Processes raw image bytes and returns a `Future` yielding a vector of `OcrResult` [crates/liteparse/src/ocr/mod.rs:47-59]().

### Data Structures
OCR results are standardized into the `OcrResult` struct [crates/liteparse/src/ocr/mod.rs:12-24]():

| Field | Type | Description |
| :--- | :--- | :--- |
| `text` | `String` | The recognized text string. |
| `bbox` | `[f32; 4]` | Pixel coordinates: `[x1, y1, x2, y2]` (left, top, right, bottom). |
| `confidence` | `f32` | Score between `0.0` and `1.0`. |
| `polygon` | `Option<[[f32; 2]; 4]>` | Optional 4-point polygon to recover rotation [crates/liteparse/src/ocr/mod.rs:18-23](). |

**Sources:** [crates/liteparse/src/ocr/mod.rs:1-82]()

## OCR Triggering and Complexity Analysis

OCR is not applied blindly. The `calculate_page_complexity()` function [crates/liteparse/src/ocr_merge.rs:144-147]() evaluates each page to determine if OCR is necessary.

### Complexity Reasons
A page is flagged for OCR if it matches any `ComplexityReason` [crates/liteparse/src/ocr_merge.rs:56-83]():
*   **`Scanned`**: Full-page raster with little native text [crates/liteparse/src/ocr_merge.rs:59-59]().
*   **`Garbled`**: Native text decodes to garbage (broken cmap) [crates/liteparse/src/ocr_merge.rs:72-72]().
*   **`VectorText`**: Text painted as filled vector outlines [crates/liteparse/src/ocr_merge.rs:75-75]().
*   **`SparseText` / `NoText`**: Low text coverage or no text layer at all [crates/liteparse/src/ocr_merge.rs:64-67]().

### Rendering Pipeline
If `needs_ocr` is true, the page enters the `render_pages_for_ocr()` pipeline [crates/liteparse/src/ocr_merge.rs:312-315](). Pages are rendered into `RenderedPage` structs [crates/liteparse/src/ocr_merge.rs:41-49]() at the configured DPI, limited by `MAX_OCR_RENDER_LONG_EDGE_PX` (4096px) to prevent memory exhaustion [crates/liteparse/src/ocr_merge.rs:356-356]().

**Sources:** [crates/liteparse/src/ocr_merge.rs:41-147](), [crates/liteparse/src/ocr_merge.rs:312-380]()

## Available Engines

LiteParse supports multiple OCR workflows via Cargo features and configuration.

### Engine Comparison

| Engine | Implementation | Best For | Cargo Feature |
| :--- | :--- | :--- | :--- |
| **TesseractOcrEngine** | `tesseract-rs` (C++ bindings) | Local, offline processing | `tesseract` |
| **HttpOcrEngine** | `reqwest` (REST client) | GPU-accelerated servers | Always available |

### 1. Tesseract OCR Engine
The `TesseractOcrEngine` [crates/liteparse/src/ocr/tesseract.rs:9-11]() uses local Tesseract installations. It handles automatic language data (`.traineddata`) downloading [crates/liteparse/src/ocr/tesseract.rs:185-188]() and uses `PSM_AUTO` segmentation for complex layouts [crates/liteparse/src/ocr/tesseract.rs:96-96]().

For details, see [Tesseract OCR Engine](#5.1).

### 2. HTTP OCR Engine and External Servers
The `HttpOcrEngine` [crates/liteparse/src/ocr/http_simple.rs:101-108]() allows offloading OCR to external servers (EasyOCR, PaddleOCR, SuryaOCR). It supports **request hedging** via `ocr_hedge_delays_ms` to reduce tail latency [crates/liteparse/src/ocr/http_simple.rs:133-140]().

For details, see [HTTP OCR Engine and External OCR Servers](#5.2).

**Sources:** [crates/liteparse/src/ocr/tesseract.rs:1-151](), [crates/liteparse/src/ocr/http_simple.rs:1-155]()

## Subsystem Entity Map

The following diagrams bridge the gap between configuration and code execution.

### OCR Component Hierarchy

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["LiteParseConfig"]
        ExternalServer["OCR Server (EasyOCR/PaddleOCR/Surya)"]
    end

    subgraph "Code Entity Space"
        LP["LiteParse (crates/liteparse/src/parser.rs)"]
        Trait["trait OcrEngine (crates/liteparse/src/ocr/mod.rs)"]
        Tess["TesseractOcrEngine (crates/liteparse/src/ocr/tesseract.rs)"]
        Http["HttpOcrEngine (crates/liteparse/src/ocr/http_simple.rs)"]
        Calc["calculate_page_complexity (crates/liteparse/src/ocr_merge.rs)"]
    end

    UserConfig -- "ocr_server_url" --> LP
    LP -- "checks" --> Calc
    Calc -- "returns" --> ComplexityReason["ComplexityReason enum"]
    LP -- "invokes via trait" --> Trait
    Trait <|-- Tess
    Trait <|-- Http
    Http -- "POST /ocr" --> ExternalServer
```
**Sources:** [crates/liteparse/src/ocr/mod.rs:40-60](), [crates/liteparse/src/ocr_merge.rs:56-83](), [crates/liteparse/src/ocr/http_simple.rs:101-108]()

### Execution and Merging Pipeline
This diagram shows the transformation from a raw PDF document to merged text.

```mermaid
graph LR
    subgraph "Preparation"
        Doc["pdfium::Document"] --> Render["render_pages_for_ocr"]
        Render --> RP["RenderedPage (RGB/Gray bytes)"]
    end

    subgraph "Execution"
        RP --> Rec["OcrEngine::recognize"]
        Rec --> Res["OcrResult (bbox, text, confidence)"]
    end

    subgraph "Merging"
        Res --> Merge["ocr_and_merge_rendered (ocr_merge.rs)"]
        Merge --> Overlap["overlaps_existing_text check"]
        Overlap --> Final["TextItem (merged into Page)"]
    end
```
**Sources:** [crates/liteparse/src/ocr_merge.rs:312-380](), [crates/liteparse/src/ocr_merge.rs:411-450](), [crates/liteparse/src/ocr/mod.rs:12-24]()

## OCR Merge and Page Rendering
The final stage is the integration of OCR text with native PDF text. This involves:
*   **Coordinate Scaling**: Mapping pixel `bbox` values back to 72 DPI PDF points [crates/liteparse/src/ocr_merge.rs:480-485]().
*   **Overlap Filtering**: Discarding OCR text that duplicates native text within a 2.0pt tolerance [crates/liteparse/src/ocr_merge.rs:583-583]().
*   **Garble Removal**: Stripping corrupt native text if the page was flagged as `Garbled` [crates/liteparse/src/ocr_merge.rs:527-535]().

For details, see [OCR Merge and Page Rendering](#5.3).

---

