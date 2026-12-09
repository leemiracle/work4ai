<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumemeyer/watermarks-remover · extra page PDF Cleaning Pipeline · fetched 2026-11-28 -->

# PDF Cleaning Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/scripts/clean_file.py](service/scripts/clean_file.py)
- [service/scripts/container_meta.py](service/scripts/container_meta.py)
- [tests/test_clean_options_normalize_spaces.py](tests/test_clean_options_normalize_spaces.py)
- [tests/test_container_meta.py](tests/test_container_meta.py)
- [tests/test_embedded_data_uris.py](tests/test_embedded_data_uris.py)
- [tests/test_pdf_attachments.py](tests/test_pdf_attachments.py)
- [tests/test_pdf_deep_images.py](tests/test_pdf_deep_images.py)
- [tests/test_pdf_structural_rewrite.py](tests/test_pdf_structural_rewrite.py)
- [tests/test_security_hardening.py](tests/test_security_hardening.py)

</details>



## Purpose and Scope

The PDF cleaning pipeline provides multi-stage remediation for Portable Document Format (`.pdf`) files. Because PDF documents act as complex compound containers supporting incremental updates, embedded image XObjects, and file attachments (paperclips), standard single-pass metadata stripping leaves critical provenance vectors exposed. The pipeline implemented in `service/scripts/container_meta.py` orchestrates a sequential defense consisting of document-level stripping (`exiftool`), structural rewriting against incremental update leaks (`qpdf`), deep-image re-distillation rungs (`ghostscript`), recursive attachment cleaning, and robust degraded-mode fallbacks when optional binary tools are absent.

Sources: `service/scripts/container_meta.py`, `tests/test_pdf_deep_images.py`, `tests/test_pdf_structural_rewrite.py`, `tests/test_pdf_attachments.py`

---

## Multi-Stage Pipeline Architecture

The PDF remediation workflow flows through distinct sequential stages within `clean_pdf()` in `container_meta.py`. Each stage addresses a specific persistence layer inherent to the PDF format specification.

```mermaid
graph TD
    subcode["Code Entity Space: clean_pdf() execution flow"]
        Start["Input PDF File"] --> Stage1["exiftool -all= document strip"]
        Stage1 --> Stage2["qpdf structural rewrite / linearize"]
        Stage2 --> Stage3{"Deep Images Pass?"}
        Stage3 -- "--deep-images auto/always" --> GS["Ghostscript re-distillation"]
        Stage3 -- "never/lossless" --> Stage4
        GS --> Stage4{"Attachments Pass?"}
        Stage4 -- "--clean-attachments always/auto" --> Att["Extract and Clean Attachments via qpdf"]
        Stage4 -- "never" --> Output["Final Cleaned PDF"]
        Att --> Output
    end
```

Sources: `service/scripts/container_meta.py`, `tests/test_pdf_deep_images.py`, `tests/test_pdf_structural_rewrite.py`

---

## Stage 1: Document-Level Provenance Stripping (`exiftool`)

The initial layer targets document-level metadata dictionaries (`/Info`, `/Metadata` streams containing XMP packets, and catalog-level keys) by invoking `exiftool` with the `-all=` flag. This removes top-level properties such as producer strings, creator tools, and creation timestamps. 

However, `exiftool` operates via incremental updates by default, appending new object definitions and updating the trailer dictionary while leaving the original object payload bytes resident within the file structure.

Sources: `service/scripts/container_meta.py`, `tests/test_pdf_structural_rewrite.py`

---

## Stage 2: Structural Rewrite and Incremental Leak Prevention (`qpdf`)

To neutralize incremental update leaks (where an adversary or automated audit tool can recover pre-cleaning metadata using `-PDF-update:all=` or by scanning unreferenced object streams), `clean_pdf()` subjects the file to a structural rewrite using `qpdf`.

```mermaid
graph LR
    subcode2["Code Entity Space: qpdf Structural Rewrite"]
        Inc["Incremental PDF (Exiftool Updated)"] --> QPDF["qpdf --linearize / --restream"]
        QPDF --> Rebuilt["Fully Serialized Single-Pass PDF"]
        Rebuilt --> Drop["Unreferenced Objects / Info Dictionaries Dropped"]
    end
```

If `qpdf` is unavailable, the pipeline falls back to a degraded mode and reports an incremental leak warning in the inspection and cleaning metadata dictionary (`structural_rewrite: false`), refusing to claim complete erasure of hidden byte sequences.

Sources: `service/scripts/container_meta.py`, `tests/test_pdf_structural_rewrite.py`

---

## Stage 3: Deep-Image Pass Rungs (`ghostscript`)

Metadata such as EXIF blocks, XMP packets, or C2PA JUMBF manifests (APP11 markers) can be embedded directly within raster image XObjects inside the PDF stream. Neither document-level `exiftool` runs nor `qpdf` structural re-serialization inspect or strip payloads encapsulated within compressed image streams.

The pipeline invokes Ghostscript through configurable rungs controlled by the `--deep-images` CLI flag (`auto`, `always`, `lossless`, `never`):
- **`auto`**: Triggers Ghostscript re-distillation only if AI or C2PA markers survive the initial document strip pass.
- **`always`**: Unconditionally processes the document through Ghostscript to clear non-AI EXIF and container metadata from embedded raster objects.
- **`lossless`**: Re-distills while avoiding aggressive lossy recompression of image streams where possible.
- **`never`**: Bypasses the deep-image pass entirely.

Sources: `service/scripts/container_meta.py`, `tests/test_pdf_deep_images.py`

---

## Stage 4: Recursive Attachment Remediation (`clean_attachments`)

PDFs can store arbitrary files as embedded attachments (paperclips). These embedded files may carry their own AI provenance or watermarks. Controlled by the `--clean-attachments` parameter (`always`, `auto`, `never`), the pipeline extracts each attachment using `qpdf` commands (`--show-attachment`), routes it recursively through the unified cleaning router (`clean_file.py`), and re-embeds the cleaned payload back into the container structure.

| Option | Behavior |
| :--- | :--- |
| `always` (Default) | Strips metadata from every embedded file attachment unconditionally. |
| `auto` | Scans attachments and only cleans those exhibiting active AI/C2PA markers. |
| `never` | Leaves file attachments untouched within the container. |

Sources: `service/scripts/container_meta.py`, `service/scripts/clean_file.py`, `tests/test_pdf_attachments.py`

---

## Stage 5: Degraded-Mode Fallbacks and Error Resilience

The PDF pipeline is designed to maintain operational stability even when external binary dependencies (`exiftool`, `qpdf`, `gs`) are partially or entirely missing from the execution environment.

```mermaid
graph TD
    subcode3["Code Entity Space: Binary Probe and Fallback Logic"]
        Probe["which('exiftool'), which('qpdf'), which_ghostscript()"] --> CheckTools{"Binaries Present?"}
        CheckTools -- "Yes" --> FullPipeline["Execute Exiftool -> qpdf -> Ghostscript -> Attachments"]
        CheckTools -- "No / Partial" --> Degraded["Execute Python-native fallback & set status flags"]
        Degraded --> Report["Return actions and metadata dict with warning states"]
    end
```

When required binaries fail with non-zero exit codes (e.g., `qpdf` returning warning code `3` or failure code `2`), the pipeline captures stderr, logs actionable warnings, preserves intermediate safe outputs (such as the base `exiftool` output if `qpdf` encounters a fatal parse error), and populates result dictionaries to inform calling agents or HTTP service endpoints.

Sources: `service/scripts/container_meta.py`, `tests/test_pdf_structural_rewrite.py`, `tests/test_pdf_attachments.py`

---

