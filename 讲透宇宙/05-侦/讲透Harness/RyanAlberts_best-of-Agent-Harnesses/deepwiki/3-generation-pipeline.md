<!-- source: DeepWiki mcp.deepwiki.com · repo RyanAlberts/best-of-Agent-Harnesses · page 3 Generation Pipeline · fetched 2026-11-13 -->

# Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate.py](scripts/generate.py)

</details>



## Purpose and Scope
This section covers the deterministic build infrastructure of `best-of-Agent-Harnesses`. The entire catalog—including `README.md`, `projects.yaml`, machine-readable data feeds, and vector/raster visual assets—is generated programmatically from structured Python data structures and auxiliary scripts. The primary entry point is `scripts/generate.py`, backed by a suite of maintenance and compilation utilities. 

For complete technical specifications, see the child pages:
- [generate.py Internals](#3.1)
- [Visual Assets: Landscape and Axes SVGs](#3.2)
- [Maintenance Scripts](#3.3)
- [Static Site Build (build_site.py)](#3.4)

### Generation Pipeline Architecture
```mermaid
graph TD
    sub5["NaturalLanguageSpace: ProjectDefinitions"] -->|"Dataclass Instances"| sub6["CodeEntitySpace: scripts/generate.py"]
    sub6 -->|"YAML Serialization"| sub7["CodeEntitySpace: projects.yaml"]
    sub6 -->|"Markdown Rendering"| sub8["CodeEntitySpace: README.md"]
    sub6 -->|"JSON Serialization"| sub9["CodeEntitySpace: harnesses.json"]
    sub6 -->|"SVG Plotting"| sub10["CodeEntitySpace: landscape.svg"]
```
*Figure 1: Mapping natural language project metadata to generated file artifacts via `generate.py`.*

Sources: `scripts/generate.py:1-34`

---

## 3.1 generate.py Internals
The core generator coordinates project metadata parsing, tag auto-discovery via `auto_tag()` [scripts/generate.py:70-92] using `TAG_RULES` [scripts/generate.py:38-61], orphan validation, and asset emission. It enforces a strict "no-hand-edit" policy on derived files: all manual contributions must target the generator source or structured attribute files, ensuring reproducibility across CI runs.

For deep-dive details on execution flow, main loop structures, and data emitters, see [generate.py Internals](#3.1).

Sources: `scripts/generate.py:1-92`

---

## 3.2 Visual Assets: Landscape and Axes SVGs
Catalog visualizations such as `landscape.svg`, `axes-grid.svg`, `harness-spread.svg`, and `social-preview.svg` are rendered programmatically. These assets map qualitative dimensions like autonomy tiers, recovery capabilities, and adoption surfaces into spatial coordinates, reflecting the distribution of agent harnesses across the ecosystem.

For details on coordinate calculations, layout engines, and SVG generation routines, see [Visual Assets: Landscape and Axes SVGs](#3.2).

### Visual Rendering Pipeline
```mermaid
graph TD
    sub11["NaturalLanguageSpace: CatalogMetadata"] -->|"Attributes and Tiers"| sub12["CodeEntitySpace: scripts/generate.py"]
    sub12 -->|"Layout Engine"| sub13["CodeEntitySpace: landscape.svg"]
    sub12 -->|"Grid Mapping"| sub14["CodeEntitySpace: axes-grid.svg"]
    sub12 -->|"Spread Algorithm"| sub15["CodeEntitySpace: harness-spread.svg"]
```
*Figure 2: Transformation of catalog metadata into visual SVG artifacts.*

Sources: `scripts/generate.py:120-140`

---

## 3.3 Maintenance Scripts
A collection of auxiliary scripts supports the continuous update lifecycle of the repository. These include `refresh_stars.py` for GitHub metric synchronization, `write_queue.py` and `discover_candidates.py` for curation pipelines, `refresh_contributors.py`, `check_integrity.py` for structural validation, and `snapshot_traffic.py`.

For specific script arguments, cron triggers, and state management routines, see [Maintenance Scripts](#3.3).

Sources: `scripts/generate.py:1-12`

---

## 3.4 Static Site Build (build_site.py)
The GitHub Pages web interface is compiled via `build_site.py`, which consumes the structured outputs of `generate.py`. It generates dedicated pages for individual projects, category aggregations, and comparison matrices, injecting SEO metadata, JSON-LD structured data, canonical URLs, and XML sitemaps.

For template rendering logic, URL routing, and asset bundling, see [Static Site Build (build_site.py)](#3.4).

Sources: `scripts/generate.py:1-12`

---

