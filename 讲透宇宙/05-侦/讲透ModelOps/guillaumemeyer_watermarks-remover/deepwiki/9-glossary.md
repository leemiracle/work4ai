<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumemeyer/watermarks-remover · page 9 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [service/scripts/av_meta.py](service/scripts/av_meta.py)
- [service/scripts/container_meta.py](service/scripts/container_meta.py)
- [service/scripts/image_meta.py](service/scripts/image_meta.py)
- [skills/remove-ai-marks/SKILL.md](skills/remove-ai-marks/SKILL.md)
- [skills/remove-ai-marks/references/removal-matrix.md](skills/remove-ai-marks/references/removal-matrix.md)
- [tests/test_ai_generator_hints.py](tests/test_ai_generator_hints.py)
- [tests/test_av_meta.py](tests/test_av_meta.py)
- [tests/test_container_meta.py](tests/test_container_meta.py)
- [tests/test_embedded_data_uris.py](tests/test_embedded_data_uris.py)
- [tests/test_security_hardening.py](tests/test_security_hardening.py)
- [tests/test_truncated_tail_preserved.py](tests/test_truncated_tail_preserved.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, abbreviations, architectural components, and domain concepts used throughout the `watermarks-remover` repository. It provides technical definitions, data flow contexts, and direct code pointers to bridge conceptual terminology with concrete implementations across the HTTP service [`service/`](), agent skills [`skills/`](), and test suites [`tests/`]().

---

## 1. Core Domain Concepts and Terminology

### 1.1 Layer A and Layer B Watermarking
*   **Layer A (Deterministic):** Refers to edit-based watermarks embedded via invisible Unicode characters, zero-width spaces, bidi controls, variation selectors, tag characters, and Latin confusables. These do not affect text semantics and are cleaned deterministically.
    *   *Implementation:* [service/scripts/text_unicode.py:1-271]()
*   **Layer B (Statistical):** Refers to generative token-sampling watermarks (such as SynthID-Text or Kirchenbauer green-list methods) embedded in the probability distribution of generated tokens. These require semantic rewriting tactics rather than simple character stripping.
    *   *Implementation:* [skills/remove-ai-marks/references/removal-matrix.md:44-54]()

### 1.2 Provenance and Container Standards
*   **C2PA (Coalition for Content Provenance and Authenticity):** An open standard for embedding cryptographically signed tamper-evident manifests in digital media containers.
    *   *Implementation:* [service/scripts/image_meta.py:77-87]()
*   **JUMBF (JPEG Universal Metadata Box Format):** A container and serialization format (ISO/IEC 19566-5) used by C2PA to store structured metadata manifests within raster image chunks and ISOBMFF boxes.
    *   *Implementation:* [service/scripts/image_meta.py:77-87]()
*   **ISOBMFF (ISO Base Media File Format):** The container standard (ISO/IEC 14496-12) underlying MP4, MOV, M4A, M4V, AVIF, and HEIC files, where C2PA manifests are stored in `jumb` and `uuid` boxes.
    *   *Implementation:* [service/scripts/av_meta.py:68-156]()
*   **OOXML parts:** The individual XML components (e.g., `word/document.xml`, `docProps/core.xml`, `customXml/`) contained within zipped Office Open XML documents (DOCX, XLSX, PPTX) inspected and scrubbed for provenance.
    *   *Implementation:* [service/scripts/container_meta.py:132-148]()

### 1.3 Detection, Scoring, and Purification Mechanisms
*   **SynthID:** Google's multi-modal watermarking technology applied to text (via tournament sampling) and pixel data (via spread-spectrum frequency modification).
    *   *Implementation:* [service/scripts/image_meta.py:36-42]()
*   **MarkLLM:** An open-source toolkit and framework used for text watermark generation, detection, and evaluation, integrated via evaluation benchmarks and detection sidecars.
    *   *Implementation:* [skills/remove-ai-marks/SKILL.md:60-64]()
*   **MarkDiffusion:** An optional research harness and purification pipeline focused on diffusion-based image watermarks (such as Tree-Ring).
    *   *Implementation:* [skills/remove-ai-marks/references/removal-matrix.md:20-21]()
*   **CtrlRegen:** A PyTorch-based diffusion model backend used for pixel-domain watermark purification and image regeneration. Requires higher address-space resource limits (`WATERMARKS_CTRLREGEN_RLIMIT_AS`).
    *   *Implementation:* [service/scripts/image_meta.py:46-60]()
*   **keyed-Gumbel:** An exponential-family / Gumbel-based token watermarking scheme (Aaronson-style) tested via detection scripts.
    *   *Implementation:* [skills/remove-ai-marks/references/removal-matrix.md:36-37]()
*   **s\* estimator:** A black-box watermark estimation statistic computed in the watermark-stealing research module (`stealer/`) to approximate secret key distributions.
    *   *Implementation:* [skills/remove-ai-marks/references/removal-matrix.md:26-27]()

### 1.4 Processing Strategies and Safety Invariants
*   **Deep-image pass:** A multi-rung PDF remediation process that inspects and cleans metadata carried inside embedded raster images or attachments.
    *   *Implementation:* [skills/remove-ai-marks/SKILL.md:92-100]()
*   **Structural rewrite:** The strongest Layer B text rewriting tactic (or qpdf structural rewrite for PDFs) that reconstructs prose from outlines or structural representations to break generative sampling watermarks.
    *   *Implementation:* [skills/remove-ai-marks/references/removal-matrix.md:44-54]()
*   **Zip budget:** Cumulative decompressed size safety caps (`MAX_ZIP_DECOMPRESSED_BYTES = 128 * 1024 * 1024`) enforced during archive traversal to defend against zip bomb attacks.
    *   *Implementation:* [service/scripts/container_meta.py:66-135](), [tests/test_security_hardening.py:59-130]()
*   **No-op guard:** A verification mechanism ensuring that files or text already free of provenance marks are left byte-identical, preserving file modification timestamps (`mtime`) and preventing unnecessary file watcher triggers.
    *   *Implementation:* [tests/test_embedded_data_uris.py:157-172]()
*   **Removal margin:** The quantified difference in detection confidence scores or metric thresholds measured before and after applying a cleaning or rewrite pipeline.
    *   *Implementation:* [skills/remove-ai-marks/references/removal-matrix.md:3-36]()
*   **Actionable file:** A file identified by the audit library (`scan_file` / `is_actionable`) as containing target watermarks or provenance metadata, triggering remediation actions.
    *   *Implementation:* [README.md:92-97]()
*   **SARIF:** Static Analysis Results Interchange Format (version 2.1.0), used by audit runners to output structured inspection findings.
    *   *Implementation:* [README.md:94-96]()

Sources: [service/scripts/container_meta.py:66-135](), [service/scripts/image_meta.py:36-87](), [service/scripts/av_meta.py:68-156](), [skills/remove-ai-marks/SKILL.md:60-100](), [skills/remove-ai-marks/references/removal-matrix.md:3-54](), [tests/test_security_hardening.py:59-130](), [tests/test_embedded_data_uris.py:157-172]()

---

## 2. Natural Language to Code Entity Mappings

To assist developers in navigating the codebase, the following diagrams bridge abstract domain concepts and natural language descriptions to exact code entities and functions.

### Diagram: Natural Language to Code Mapping (Text & Containers)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""InvisibleCharacters""]
        B[""AIWritingStyle""]
        C[""ConfusableLetters""]
        D[""ZipBombProtection""]
    end

    subgraph "CodeEntitySpace"
        A --> E["STRIP_CODEPOINTS"]
        C --> F["LATIN_CONFUSABLES"]
        E & F --> G["inspect_text"]
        G --> H["clean_text"]
        B --> I["rewrite_text"]
        D --> J["_check_zip_budget"]
    end

    style G stroke-width:2px
    style H stroke-width:2px
    style I stroke-width:2px
    style J stroke-width:2px
```
Sources: [service/scripts/container_meta.py:66-110](), [skills/remove-ai-marks/references/removal-matrix.md:44-54]()

### Diagram: Natural Language to Code Mapping (Media & Provenance)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        K[""ContentCredentials""]
        L[""PixelWatermark""]
        M[""AlreadyCleanGuard""]
    end

    subgraph "CodeEntitySpace"
        K --> N["inspect_isobmff"]
        K --> O["_contains_c2pa_prov_box"]
        L --> P["ctrlregen_preexec_fn"]
        M --> Q["_read_zip_member"]
    end

    style N stroke-width:2px
    style O stroke-width:2px
    style P stroke-width:2px
    style Q stroke-width:2px
```
Sources: [service/scripts/image_meta.py:46-64](), [service/scripts/image_meta.py:77-87](), [service/scripts/container_meta.py:112-135]()

---

## 3. Summary of Abbreviations

| Abbreviation | Expanded Term | Primary Module / Reference |
| :--- | :--- | :--- |
| **C2PA** | Coalition for Content Provenance and Authenticity | [service/scripts/image_meta.py]() |
| **ISOBMFF** | ISO Base Media File Format | [service/scripts/av_meta.py]() |
| **JUMBF** | JPEG Universal Metadata Box Format | [service/scripts/image_meta.py]() |
| **OOXML** | Office Open XML | [service/scripts/container_meta.py]() |
| **SARIF** | Static Analysis Results Interchange Format | [README.md]() |
| **ZWSP / ZWJ / ZWNJ** | Zero-Width Space / Joiner / Non-Joiner | [service/scripts/text_unicode.py]() |

Sources: [README.md](), [service/scripts/container_meta.py](), [service/scripts/image_meta.py](), [service/scripts/av_meta.py]()