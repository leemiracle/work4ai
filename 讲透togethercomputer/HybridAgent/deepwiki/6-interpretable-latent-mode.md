<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/HybridAgent · page 6 Interpretable Latent Mode · fetched 2026-12-02 -->

# Interpretable Latent Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [interpretable_latent_mode/README.md](interpretable_latent_mode/README.md)
- [interpretable_latent_mode/__init__.py](interpretable_latent_mode/__init__.py)

</details>



## Purpose and Scope

HybridAgent's latent mode operates in a decoding-free space, maintaining thoughts and multi-step reasoning internally via continuous representations [interpretable_latent_mode/README.md:3-5](). The `interpretable_latent_mode` package maps these latent steps to nearest-token embeddings, translating latent spans into readable pseudo-text aligned with standard text reasoning, tool calls, and observations [interpretable_latent_mode/README.md:3-6](). 

This parent page provides a high-level overview of the latent inspection subsystem, including how traces are captured and rendered. For deep technical implementation details, refer to the child pages:
- [Trace Capture API](#6.1) — covers `inspect()`, `LatentRecordingEngine`, the `HybridTrace`/`Segment`/`LatentStep` data model, and `trace_from_record()`.
- [HTML and Terminal Rendering](#6.2) — covers `render_html()`, `render_text()`, readability shading, candidate hovers, and CLI execution flags in `__main__.py`.

---

## High-Level Architecture

The latent inspection subsystem bridges raw latent generation states with human-readable representations. During generation, the recording engine intercepts latent states, performs nearest-token lookups against the tokenizer embedding matrix, and computes cosine similarities (readability scores). 

```mermaid
graph TD
    A["Raw Model Latent States"] -->|Intercepted by| B["LatentRecordingEngine\ninterpretable_latent_mode/trace.py"]
    B -->|Produces| C["HybridTrace Data Model\ninterpretable_latent_mode/trace.py"]
    C -->|Rendered via| D["render_text / render_html\ninterpretable_latent_mode/render.py"]
    D -->|Outputs| E["Terminal View / Self-Contained HTML Report"]
```
*Sources: [interpretable_latent_mode/__init__.py:1-11](), [interpretable_latent_mode/README.md:1-126]()*

---

## Core Components Overview

The package exposes a compact Python API and command-line interface for running inspections, parsing traces, and exporting inspection reports [interpretable_latent_mode/__init__.py:1-11]().

```mermaid
graph TD
    subgraph "CLI & Python Entrypoints"
    CLI["interpretable_latent_mode.__main__"] -->|Calls| INS["inspect()\ninterpretable_latent_mode/trace.py"]
    API["Python Script API"] -->|Calls| INS
    end
    subgraph "Data Representation"
    INS -->|Generates| TRACE["HybridTrace\ninterpretable_latent_mode/trace.py"]
    TRACE -->|Contains| SEG["Segment\ninterpretable_latent_mode/trace.py"]
    TRACE -->|Contains| STEP["LatentStep\ninterpretable_latent_mode/trace.py"]
    end
    subgraph "Renderers"
    TRACE -->|Rendered by| RT["render_text()\ninterpretable_latent_mode/render.py"]
    TRACE -->|Rendered by| RH["render_html()\ninterpretable_latent_mode/render.py"]
    end
```
*Sources: [interpretable_latent_mode/__init__.py:1-11](), [interpretable_latent_mode/README.md:110-126]()*

---

## Trace Capture

The trace capture mechanism hooks directly into the generation loop. Rather than executing standard text decoding during latent spans, `LatentRecordingEngine` records activation vectors, evaluates their proximity to vocabulary embeddings, and tracks step-level metrics such as cosine similarity and top-$k$ candidate tokens.

For complete implementation details, data models (`HybridTrace`, `Segment`, `LatentStep`), and extraction workflows, see [Trace Capture API](#6.1).

*Sources: [interpretable_latent_mode/README.md:110-126](), [interpretable_latent_mode/__init__.py:5-7]()*

---

## Rendering and Output Formats

Once a `HybridTrace` is captured, it can be rendered into terminal-friendly text or fully self-contained HTML reports featuring dark/light themes, readability heatmaps, hover candidate inspection, and collapsible step tables [interpretable_latent_mode/README.md:26-33](). 

For complete documentation on terminal formatting, HTML templates, readability shading, and CLI flags, see [HTML and Terminal Rendering](#6.2).

*Sources: [interpretable_latent_mode/README.md:20-33](), [interpretable_latent_mode/__init__.py:5-7]()*

---

