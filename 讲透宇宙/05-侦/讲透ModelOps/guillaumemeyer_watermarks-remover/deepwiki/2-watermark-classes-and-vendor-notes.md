<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumemeyer/watermarks-remover · page 2 Watermark Classes and Vendor Notes · fetched 2026-11-28 -->

# Watermark Classes and Vendor Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/remove-ai-marks/references/mark-classes.md](skills/remove-ai-marks/references/mark-classes.md)
- [skills/remove-ai-marks/references/removal-matrix.md](skills/remove-ai-marks/references/removal-matrix.md)
- [tests/test_prose_values_not_provenance.py](tests/test_prose_values_not_provenance.py)

</details>



This page provides a high-level taxonomy of the AI watermarking techniques targeted by `watermarks-remover`. The project categorizes these marks based on their technical implementation—ranging from invisible Unicode characters to statistical sampling biases—and their persistence within file containers.

## Overview of the Watermark Taxonomy

The codebase distinguishes between **hard-bound** marks (removable metadata and characters) and **soft-bound** marks (statistical or signal-based patterns) [skills/remove-ai-marks/references/mark-classes.md:43-50]().

| Category | Type | Scope | Method |
| :--- | :--- | :--- | :--- |
| **Layer A** | Edit-based | In-scope | Deterministic scrubbing of Unicode/homoglyphs via `service/scripts/text_unicode.py` |
| **Layer B** | Generative | In-scope | Statistical rewriting (paraphrase/back-translate) via `service/scripts/rewrite_text.py` |
| **Metadata** | File-based | In-scope | Stripping C2PA, EXIF, XMP, and OOXML properties via `service/scripts/image_meta.py` and `service/scripts/container_meta.py` |
| **Backdoors** | Data-driven | Out-of-scope | Model-side trigger behaviors |
| **Media Signal** | Pixel/Audio | Out-of-scope | Deep-signal watermarks (e.g., SynthID-Pixel) |

Sources: [skills/remove-ai-marks/references/mark-classes.md:1-62](), [service/scripts/text_unicode.py:1-40]()

## Mark Classes: Layer A, B, and File Metadata

The project addresses five distinct mark classes, though only the first four are within the removal scope.

1. **Edit-based Unicode/Homoglyphs (Layer A):** These are "hard" marks injected into text, such as Zero-Width Spaces (ZWSP), bidi controls, or tag characters [skills/remove-ai-marks/references/mark-classes.md:3-18]().
2. **Generative/Statistical Token-Sampling (Layer B):** These marks reside in the statistical distribution of word choices (e.g., SynthID-Text). They are "soft" marks because there is no specific character to delete [skills/remove-ai-marks/references/mark-classes.md:25-32]().
3. **Data-driven Backdoors:** Identifiable behaviors baked into the model weights via fine-tuning. These are out of scope as they require model-side modification [skills/remove-ai-marks/references/mark-classes.md:33-38]().
4. **File Provenance Metadata:** Structured data attached to file containers (PNG chunks, PDF XMP, DOCX properties) often following the C2PA standard [skills/remove-ai-marks/references/mark-classes.md:39-68]().
5. **Pixel/Audio/Video Watermarks:** Signal-level modifications to non-text media [skills/remove-ai-marks/references/mark-classes.md:71-73]().

For a detailed breakdown of these classes, false-positive avoidance regarding prose values vs provenance (`[tests/test_prose_values_not_provenance.py:1-42]()`), and the hard-bound vs soft-bound distinction, see **[Mark Classes: Layer A, B, and File Metadata](#2.1)**.

Sources: [skills/remove-ai-marks/references/mark-classes.md:1-73](), [tests/test_prose_values_not_provenance.py:1-42]()

### Taxonomy to Code Entities

```mermaid
---
title: "Watermark Taxonomy to Code Entities"
---
graph TD
    LayerA["EditBasedUnicode"] --> TextUnicode["service/scripts/text_unicode.py"]
    LayerB["StatisticalSampling"] --> RewriteText["service/scripts/rewrite_text.py"]
    Meta["FileMetadataC2PA"] --> ImageMeta["service/scripts/image_meta.py"]
    Meta --> ContainerMeta["service/scripts/container_meta.py"]
    Meta --> AvMeta["service/scripts/av_meta.py"]
```
Sources: [skills/remove-ai-marks/references/mark-classes.md:1-62](), [service/scripts/text_unicode.py:1-30]()

## Vendor-Specific Watermarking: Claude, Gemini, OpenAI, and Open-Weight Models

Different AI vendors employ varying strategies for content provenance. This project maps these strategies to its internal processing layers [skills/remove-ai-marks/references/vendor-notes.md:1-64]().

* **Anthropic/Claude:** Utilizes Unicode injection (Layer A), C2PA file metadata, and statistical sampling (Layer B) [skills/remove-ai-marks/references/vendor-notes.md:14-25]().
* **Google/Gemini:** Primarily uses SynthID-Text (tournament sampling) and SynthID-Pixel. The project targets text sampling via Layer B [skills/remove-ai-marks/references/vendor-notes.md:26-38]().
* **OpenAI:** Focuses on metadata surfaces like C2PA and generator labels in media exports [skills/remove-ai-marks/references/vendor-notes.md:39-46]().
* **Open-Weight Models:** Implements Kirchenbauer/KGW-style statistical sampling, handled via `service/scripts/rewrite_text.py` [skills/remove-ai-marks/references/vendor-notes.md:47-64]().

For per-vendor analysis and the cross-vendor hygiene rule, see **[Vendor-Specific Watermarking: Claude, Gemini, OpenAI, and Open-Weight Models](#2.2)**.

Sources: [skills/remove-ai-marks/references/vendor-notes.md:1-64](), [service/scripts/rewrite_text.py:1-50]()

## Removal Matrix

The removal process is orchestrated by unified entry points that delegate tasks based on file type and detected watermark classes [skills/remove-ai-marks/references/removal-matrix.md:1-37]().

### Removal Pipeline Dispatch

```mermaid
---
title: "Removal Pipeline Dispatch"
---
graph LR
    CleanFile["service/scripts/clean_file.py"] -->|"Text"| CleanText["service/scripts/clean_text.py"]
    CleanFile -->|"Image"| CleanImage["service/scripts/clean_image.py"]
    CleanFile -->|"Container"| ContainerMeta["service/scripts/container_meta.py"]
    CleanImage --> ExifTool["external:exiftool"]
    CleanImage --> C2PaTool["external:c2patool"]
```
Sources: [skills/remove-ai-marks/references/removal-matrix.md:1-37](), [service/scripts/clean_file.py:1-60]()

The project provides a comprehensive mapping of targets (invisible Unicode, statistical text watermarks, C2PA in images/AV, document metadata, HTML/Markdown frontmatter, and pixel watermarks) to specific removal methods, scripts, side effects, and verifiability [skills/remove-ai-marks/references/removal-matrix.md:1-27](). 

For the complete reference table, default processing pipeline, and the Layer B tactic ladder (`paraphrase`, `mlm`, `humanize`, `backtranslate`, `structural`, `code`), see **[Removal Matrix](#2.3)**.

Sources: [skills/remove-ai-marks/references/removal-matrix.md:1-57]()

---

