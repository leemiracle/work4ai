<!-- source: DeepWiki mcp.deepwiki.com · repo debpalash/VoiceStudio · page 5 Audiobook & Long-Form Synthesis · fetched 2026-11-17 -->

# Audiobook & Long-Form Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/routers/audiobook.py](backend/api/routers/audiobook.py)
- [backend/services/longform_import.py](backend/services/longform_import.py)
- [backend/services/longform_render.py](backend/services/longform_render.py)
- [backend/services/text_upload.py](backend/services/text_upload.py)
- [backend/tests/test_longform_import_epub_matter.py](backend/tests/test_longform_import_epub_matter.py)
- [backend/tests/test_longform_import_parse_failure.py](backend/tests/test_longform_import_parse_failure.py)
- [docs/electron-longform.md](docs/electron-longform.md)
- [tests/test_audiobook_preview.py](tests/test_audiobook_preview.py)
- [tests/test_cache_metadata_regression.py](tests/test_cache_metadata_regression.py)
- [tests/test_epub_member_uris.py](tests/test_epub_member_uris.py)
- [tests/test_longform_import.py](tests/test_longform_import.py)
- [tests/test_longform_limits.py](tests/test_longform_limits.py)
- [tests/test_longform_render.py](tests/test_longform_render.py)
- [tests/test_longform_segment_cache.py](tests/test_longform_segment_cache.py)
- [tests/test_resume_handoff_regression.py](tests/test_resume_handoff_regression.py)
- [tests/test_text_upload_encoding.py](tests/test_text_upload_encoding.py)

</details>



The Audiobook Editor in VoiceStudio enables the production of professional, chapterized audiobooks from extensive manuscripts. It leverages a robust backend pipeline shared with the Stories editor to handle document import, cast mapping, caching, durable resume, and final export, including a native M4B format with embedded chapter metadata.

---

### System Architecture Overview

The long-form synthesis system integrates the Audiobook and Stories editors into a unified architecture where manuscript input is parsed, synthesized by voice profiles, cached at segment and chapter levels, and finally assembled into a distributable audiobook file.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Manuscript["Manuscript (EPUB/PDF/TXT)"]
        CastMap["Cast Map [voice:NAME]"]
    end

    subgraph "Code Entity Space"
        ImportEndpoint["audiobook_import (backend/api/routers/audiobook.py)"]
        Parser["parse_audiobook_script (backend/services/audiobook.py)"]
        Synthesis["synthesize_chapter (backend/services/audiobook.py)"]
        SegmentCache["SegmentCache (backend/services/longform_render.py)"]
        RenderCmd["build_render_cmd (backend/services/longform_render.py)"]
        FFMpeg["FFmpeg Muxer"]
    end

    Manuscript --> ImportEndpoint
    ImportEndpoint --> Parser
    Parser --> Synthesis
    CastMap --> Synthesis
    Synthesis --> SegmentCache
    SegmentCache --> RenderCmd
    RenderCmd --> FFMpeg
    FFMpeg --> AudiobookFile["Final M4B/MP3"]
```

This diagram shows the flow from natural language inputs (manuscripts and cast mapping) into the backend entities responsible for import, parsing, synthesis, caching, rendering, and final muxing.

**Sources:** [backend/api/routers/audiobook.py:157-160](), [backend/services/audiobook.py:3-21](), [backend/services/longform_render.py:1-31](), [docs/electron-longform.md:1-36]()

---

### Script Parsing & Import

Long-form synthesis begins with converting diverse manuscript inputs into a chaptered script that the pipeline can consume:

- **Supported Formats:** The system ingests EPUB, PDF, plain text, and Markdown files.
- **Chapterization:** For plain text, `chapterize_plaintext` scans lines for chapter-like headings (e.g., "Chapter 1", "Prologue") to structure the text with Markdown H1 headings.
- **EPUB Parsing:** The `epub_to_chapter_script` method processes EPUB archives by reading spine order and navigation, applying front/back matter filtering, and extracting text while skipping non-narrative content like page numbers or dedications.
- **Encoding:** Uploaded files automatically decode common encodings including UTF-8 BOM, UTF-16 LE/BE, UTF-32, and Windows-1252 via shared `text_upload` utilities.
- **Voice Casting:** Inline script tags such as `[voice:NAME]` connect textual character names to user-selected voice profiles through a `voice_map`.

This parsing ensures a clean, chapter-delimited script suitable for synthesis.

For comprehensive parsing and upload details, see **[Script Parsing & Import](#5.1)**.

**Sources:** [backend/services/longform_import.py:4-125](), [backend/api/routers/audiobook.py:157-183](), [backend/services/audiobook.py:44-52](), [tests/test_longform_import.py:50-140](), [docs/electron-longform.md:9-33]()

---

### Rendering & Caching

The rendering system applies a multi-tiered cache and durable resume mechanism optimized for large-scale audiobook projects:

| Cache Layer  | Purpose                                    | Approximate Unit            |
|--------------|--------------------------------------------|----------------------------|
| **Chapter Cache** | Keyed by content hash of all spans in a chapter and voice signatures to skip full chapter re-renders | Whole chapters (WAV files) |
| **Segment Cache** | Content-addressed, per spoken span (sentence/phrase), enabling fine-grained incremental synthesis | Individual spoken segments  |

- **Caching:** `chapter_cache_key` generates SHA-1 content hashes that consider all text spans, voice parameters, and synthesis engine metadata to guarantee cache correctness.
- **Durable Resume:** Each synthesis job writes a `resume.json` manifest capturing the plan and parameters. If rendering is interrupted, resumption uses cached chapters and segments to continue where left off without re-processing.
- **Expressive Control:** Through the `ExpressiveOptions` model, users can customize synthesis parameters globally (e.g., sampling steps, emotion vectors, seed controls) and control seamless audio joins with configurable silent gaps and trimming.
- **Cache Pruning:** An LRU pruning system limits the combined size of cached WAVs to prevent unbounded storage growth, evicting oldest unused files when exceeding configured thresholds.

This layer ensures efficient, resilient audio generation that can scale to lengthy novels.

For in-depth cache structures and rendering mechanics, see **[Rendering, Caching & Export](#5.2)**.

**Sources:** [backend/services/longform_render.py:115-150](), [backend/api/routers/audiobook.py:14-20](), [backend/services/audiobook.py:69-100](), [docs/electron-longform.md:17-31]()

---

### Durable Resume Handling

The system provides robust crash-resume support:

- Jobs write durable manifests (`resume.json`) with the synthesis plan and state.
- Interruptions during HTTP streaming or server crashes do not lose progress.
- Resumption streams from the manifest, leveraging cached chapters to accelerate completion without needing the original manuscript again.
- The cache design is content-addressed, so unchanged segments or chapters never re-synthesize.
- The backend streams synthesized progress as Server-Sent Events, allowing frontend displays of render progress and stopping.

This design provides reliability for large projects that may run over long durations.

**Sources:** [backend/api/routers/audiobook.py:14-20](), [tests/test_resume_handoff_regression.py:1-155]()

---

### Post-Processing & Export

After synthesis, the pipeline assembles the final audiobook container with metadata and mastering:

```mermaid
graph LR
    subgraph "Processing Stages"
        Synth["synthesize_chapter"]
        Loudnorm["Loudness Normalization"]
        FFMETADATA["FFMETADATA1 Chapter Markers"]
        Muxing["M4B/MP3 Muxing"]
    end

    subgraph "Code Entities"
        Synth --- synth["synthesize_chapter (backend/services/audiobook.py)"]
        Loudnorm --- loud["LOUDNESS_PRESETS (backend/services/longform_render.py)"]
        FFMETADATA --- meta["build_ffmetadata (backend/services/longform_render.py)"]
        Muxing --- mux["build_render_cmd (backend/services/longform_render.py)"]
    end
```

- **Loudness Mastering:** Supports ACX (-19 LUFS integrated loudness) and Podcast (-16 LUFS) presets applying FFmpeg loudnorm filters.
- **Metadata Generation:** The `build_ffmetadata` function generates a compliant metadata file embedding chapters, as well as global audiobook tags (title, author, narrator, year, genre, description).
- **Muxing:** Final audio chapters (WAVs) are concatenated and muxed into a single M4B or MP3 with embedded chapters and optional cover art using the FFmpeg command built by `build_render_cmd`.
- **Cue Sheet Export:** A text file with timestamps and chapter titles (`HH:MM:SS<TAB>Title`) is also generated for podcast show notes or non-chapter supporting players.

The pipeline’s separation of synthesis from export enables flexible re-renders, previews, and use of external audio tools.

For a detailed exploration of export, caching, and rendering command arguments, see **[Rendering, Caching & Export](#5.2)**.

**Sources:** [backend/services/longform_render.py:3-45, 115-186](), [backend/api/routers/audiobook.py:15-17](), [docs/electron-longform.md:13-15]()

---

### Editor Features & UI Integration (High-Level)

- The Audiobook editor supports import from various sources, voice cast mapping, expressive overrides, and chapter navigation.
- Draft state persists across sessions using browser storage or Electron IndexedDB.
- The Stories editor, a sibling interface, allows multi-character, per-line voice overrides with shared caching and rendering infrastructure.
- Playback uses Vidstack with chapter-aware seeking and does not require loading entire book audio at once.
- Export dialog supports saving locally with embedded chapters and metadata.
- The frontend exposes controls for speed, emotion, seamless joins, and cast management.

For frontend integration and user workflow details, see `docs/electron-longform.md` and child page references below.

---

### Child Pages for Detailed Study

- **[Script Parsing & Import](#5.1):** Detailed mechanics of EPUB spine navigation, markup filtering, PDF extraction, text encoding detection, chapterizing, and API endpoints `/audiobook/import` and `/plan`.
- **[Rendering, Caching & Export](#5.2):** In-depth coverage of chapter and segment cache-key derivation, LRU pruning algorithms, durable resume manifest structure, loudness normalization application, ffmetadata format and generation, cue sheet creation, and ffmpeg command construction for M4B and MP3 containers.

---

This page provides the high-level context and relationships for VoiceStudio's audiobook and long-form text synthesis workflows. For implementation specifics and code-level understanding, follow the links to the child pages.

---

# Links

- [Script Parsing & Import](#5.1)
- [Rendering, Caching & Export](#5.2)

---

**Sources:**
- [backend/api/routers/audiobook.py:1-149]  
- [backend/services/audiobook.py:1-100]  
- [backend/services/longform_import.py:1-125]  
- [backend/services/longform_render.py:1-186]  
- [docs/electron-longform.md:1-36]  
- [tests/test_longform_import.py:60-140]  
- [tests/test_resume_handoff_regression.py:1-155]()

---

