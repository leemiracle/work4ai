<!-- source: DeepWiki mcp.deepwiki.com · repo run-llama/liteparse · page 6 Format Conversion Layer · fetched 2026-11-19 -->

# Format Conversion Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [crates/liteparse/Cargo.toml](crates/liteparse/Cargo.toml)
- [crates/liteparse/src/conversion.rs](crates/liteparse/src/conversion.rs)

</details>



The Format Conversion Layer is a critical preprocessing subsystem in LiteParse that normalizes diverse input formats—including Office documents, spreadsheets, and various image types—into standard PDF files. This normalization ensures that the downstream parsing pipeline, which is optimized for PDF coordinate systems and text extraction, can handle non-PDF inputs seamlessly.

## Architecture and Data Flow

The conversion process follows a strictly defined pipeline: file type detection, environment validation (checking for external tools), command execution via a managed wrapper, and RAII-based temporary file lifecycle management.

### Conversion Pipeline Overview

Title: File Normalization Flow
```mermaid
graph TD
    Input["PdfInput (Path/Bytes)"] --> Detect["guess_extension_from_data()"]
    Detect --> Branch{Extension Category}
    
    Branch -- "PDF" --> Success["Return Original"]
    
    Branch -- "Office/Spreadsheet" --> LibreOffice["convert_office_document()"]
    LibreOffice --> CmdLibre["LibreOffice (soffice) --headless"]
    
    Branch -- "Images" --> InternalRaster["Internal Rasterization (image-rs)"]
    InternalRaster --> PDFWriter["PDF Generation (DCT/Flate)"]
    
    Branch -- "SVG" --> Resvg["resvg/tiny-skia"]
    Resvg --> PDFWriter
    
    Branch -- "EPS/AI" --> Ghostscript["Ghostscript (gs)"]
    Ghostscript --> OutputPDF["Normalized PDF (Temp Dir)"]
    
    CmdLibre --> OutputPDF
    PDFWriter --> OutputPDF
    OutputPDF --> Return["PdfInputGuard (RAII)"]
```
Sources: [crates/liteparse/src/conversion.rs:104-140](), [crates/liteparse/src/conversion.rs:162-213](), [crates/liteparse/src/conversion.rs:445-480]()

## File Type Detection and Validation

LiteParse identifies file types to determine if conversion is necessary. It prioritizes magic byte detection over file extensions to ensure robustness against incorrectly named files.

### Detection Mechanisms
*   **Magic Byte Detection**: The `file-format` crate is used in `guess_extension_from_data` to identify file signatures from raw bytes, including ZIP-based office containers [crates/liteparse/src/conversion.rs:423-435]().
*   **Extension Filtering**: `is_supported_extension` checks if a file extension belongs to the known sets for Office (`OFFICE_EXTENSIONS`), Presentations, Spreadsheets, or Images [crates/liteparse/src/conversion.rs:142-156]().
*   **Text-Only Rejection**: Plain-text formats (`.txt`, `.md`, `.log`) are explicitly identified by `is_text_only_extension` [crates/liteparse/src/conversion.rs:73-75](). These are rejected during operations like `screenshot` because they lack a fixed visual layout [crates/liteparse/src/conversion.rs:77-81]().

Sources: [crates/liteparse/src/conversion.rs:18-32](), [crates/liteparse/src/conversion.rs:142-156](), [crates/liteparse/src/conversion.rs:423-435]()

## Internal Image-to-PDF Rasterization

For common image formats, LiteParse performs internal conversion to PDF without external dependencies like ImageMagick, using the `image` and `resvg` crates.

### Rasterization Logic
*   **DPI and MediaBox**: The system attempts to extract DPI from metadata (PNG `pHYs` or JPEG `JFIF`). If missing, it defaults to 72 DPI. The `MediaBox` is calculated based on pixel dimensions divided by the resolved DPI [crates/liteparse/src/conversion.rs:445-470]().
*   **Transparency**: PNG transparency is handled via `SMask` (Soft Mask) dictionaries in the generated PDF [crates/liteparse/src/conversion.rs:475-480]().
*   **Encoding**: Images are embedded using `DCTDecode` (JPEG) or `FlateDecode` (PNG/lossless) to preserve quality and minimize file size [crates/liteparse/src/conversion.rs:470-475]().
*   **SVG Support**: SVGs are rendered using `resvg` and `tiny-skia` into a `Pixmap` before being wrapped in a PDF container [crates/liteparse/src/conversion.rs:482-500]().

Sources: [crates/liteparse/src/conversion.rs:445-500](), [crates/liteparse/Cargo.toml:48-49]()

## External Tool Integration

Conversion for complex formats (like `.docx` or `.eps`) relies on specialized external binaries. LiteParse includes cross-platform logic to locate and execute these binaries.

### Tool Discovery (`resolve_command_path`)
The `resolve_command_path` function handles platform-specific command resolution [crates/liteparse/src/conversion.rs:528-562]():
*   **Windows**: Uses PowerShell's `Get-Command` to find executables and handles the `is_windows_system_convert` guard to avoid conflicts with the system's `convert.exe` [crates/liteparse/src/conversion.rs:538-553]().
*   **Unix**: Uses the `which` command [crates/liteparse/src/conversion.rs:555-559]().

### Tool-Specific Implementations
| Tool | Function | Logic |
| :--- | :--- | :--- |
| **LibreOffice** | `convert_office_document` | Uses `soffice` or `libreoffice` in `--headless` mode with a unique `-env:UserInstallation` profile to support concurrent conversion [crates/liteparse/src/conversion.rs:258-298](). |
| **Ghostscript** | `convert_svg_eps_to_pdf` | Invokes `gs` (Unix) or `gswin64c` (Windows) for vector formats like EPS and AI [crates/liteparse/src/conversion.rs:365-385](). |

Sources: [crates/liteparse/src/conversion.rs:258-298](), [crates/liteparse/src/conversion.rs:365-385](), [crates/liteparse/src/conversion.rs:528-562]()

## Implementation Details

### Concurrency and Sanitization
To ensure stability in multi-threaded environments:
1.  **Unique Profiles**: LibreOffice is invoked with a temporary `UserInstallation` path to prevent lock-file collisions between parallel `lit` processes [crates/liteparse/src/conversion.rs:287-290]().
2.  **Filename Sanitization**: After conversion, `find_pdf_in_dir` identifies the output file. Since LibreOffice may change filenames (e.g., spaces to underscores), this helper scans the temp directory for the resulting `.pdf` [crates/liteparse/src/conversion.rs:318-333]().

### Lifecycle and Resource Management (RAII)
LiteParse uses the `PdfInputGuard` struct for automatic resource cleanup [crates/liteparse/src/conversion.rs:86-89]().
*   **RAII Pattern**: The guard holds a `Vec<TempDir>`. When the guard is dropped at the end of the `parse_input` or `screenshot` scope, the underlying `tempfile::TempDir` is deleted, removing all conversion artifacts [crates/liteparse/src/conversion.rs:91-98]().
*   **WASM Constraints**: Most conversion logic is unavailable in WASM because the browser environment lacks access to system binaries and local filesystem for `tempfile` [crates/liteparse/src/conversion.rs:51-56]().

Title: Conversion Layer Code Entities
```mermaid
classDiagram
    class LiteParse {
        +parse_input(input: PdfInput)
    }
    class Conversion {
        +resolve_pdf_input()
        +convert_to_pdf()
        +convert_office_document()
        +internal_image_to_pdf()
    }
    class PdfInputGuard {
        -temps: Vec~TempDir~
        +is_converted() bool
    }
    class ResolvedCommand {
        +command: String
        +resolved_path: String
        +args: Vec~String~
    }
    
    LiteParse ..> Conversion : calls resolve_pdf_input
    Conversion ..> PdfInputGuard : creates for cleanup
    Conversion ..> ResolvedCommand : uses for execution
    PdfInputGuard ..> TempDir : owns for RAII
```
Sources: [crates/liteparse/src/conversion.rs:36-40](), [crates/liteparse/src/conversion.rs:86-98](), [crates/liteparse/src/conversion.rs:104-108](), [crates/liteparse/src/conversion.rs:162-165]()

Sources: [crates/liteparse/src/conversion.rs:86-98](), [crates/liteparse/src/conversion.rs:104-140](), [crates/liteparse/src/conversion.rs:258-298](), [crates/liteparse/src/conversion.rs:318-333](), [crates/liteparse/src/conversion.rs:445-500](), [crates/liteparse/src/conversion.rs:528-562]()

---

